#!/usr/bin/env python3
"""Manage one persistent local LeanAide + Vertex proxy process."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STATE_DIR = REPO_ROOT / ".eval-runs" / "leanaide-server"
DEFAULT_URL = "http://127.0.0.1:7654"


def _paths(state_dir: Path) -> tuple[Path, Path]:
    return state_dir / "server.json", state_dir / "server.log"


def _read_state(state_dir: Path) -> dict[str, Any]:
    state_path, _ = _paths(state_dir)
    if not state_path.is_file():
        return {}
    try:
        value = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        # os.kill(pid, 0) terminates processes on Windows; query the handle instead.
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        kernel.GetExitCodeProcess.restype = wintypes.BOOL
        kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
        kernel.CloseHandle.restype = wintypes.BOOL
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            return False
        try:
            code = wintypes.DWORD()
            return bool(kernel.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value == 259
        finally:
            kernel.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except (OSError, ProcessLookupError):
        return False
    return True


def _health(url: str, timeout: float = 2.0) -> tuple[str, str]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            payload = response.read().decode("utf-8", errors="replace")
            return "ready" if response.status == 200 else "unhealthy", payload
    except urllib.error.HTTPError as exc:
        payload = exc.read().decode("utf-8", errors="replace")
        if exc.code == 503:
            return "starting", payload
        return "failed", payload
    except (OSError, urllib.error.URLError) as exc:
        return "unreachable", str(exc)


def server_status(state_dir: Path, url: str) -> dict[str, Any]:
    state = _read_state(state_dir)
    pid = int(state.get("pid", 0) or 0)
    alive = _pid_alive(pid)
    health, detail = _health(url) if alive else ("stopped", "")
    return {**state, "pid": pid or None, "process_alive": alive,
            "status": health, "health_detail": detail}


def start_server(args: argparse.Namespace) -> int:
    from vcg_benchmark.runtime import configure_local_runtime
    configure_local_runtime(REPO_ROOT)
    state_dir = args.state_dir.resolve()
    state_dir.mkdir(parents=True, exist_ok=True)
    state_path, log_path = _paths(state_dir)
    current = server_status(state_dir, args.url)
    if current["process_alive"]:
        print(json.dumps(current, indent=2, sort_keys=True))
        return 0 if current["status"] in {"ready", "starting"} else 1

    environment = os.environ.copy()
    provider = getattr(args, "provider", os.environ.get("VCG_LLM_PROVIDER", "openai"))
    requested_model = getattr(args, "model", None)
    model = requested_model or (
        os.environ.get("OPENAI_MODEL", "gpt-5.6")
        if provider == "openai"
        else os.environ.get("ANTHROPIC_DEFAULT_SONNET_MODEL", "claude-sonnet-4-6")
    )
    environment["LEANAIDE_NUM_CANDIDATES"] = str(args.candidates)
    # LeanAide's integer flag is scaled by ten: 4 means temperature 0.4.
    environment["LEANAIDE_TEMPERATURE"] = str(args.temperature_tenths)
    environment["VCG_LLM_PROVIDER"] = provider
    if provider == "openai":
        environment["OPENAI_MODEL"] = model
    else:
        environment["ANTHROPIC_DEFAULT_SONNET_MODEL"] = model
    command = [
        sys.executable,
        str(REPO_ROOT / "scripts" / "leanaide_vertex_server.py"),
        "--leanaide-repo", str(args.leanaide_repo.resolve()),
        "--api-port", str(args.api_port),
        "--proxy-port", str(args.proxy_port),
    ]
    with log_path.open("a", encoding="utf-8") as log:
        log.write(f"\n[{datetime.now(timezone.utc).isoformat()}] starting {' '.join(command)}\n")
        log.flush()
        process = subprocess.Popen(
            command,
            cwd=REPO_ROOT,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            **({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
               if os.name == "nt" else {"start_new_session": True}),
            close_fds=True,
        )
    state = {
        "pid": process.pid,
        "started_at": datetime.now(timezone.utc).isoformat(),
        "url": args.url,
        "provider": provider,
        "model": model,
        "candidate_count": int(environment["LEANAIDE_NUM_CANDIDATES"]),
        "temperature_tenths": int(environment["LEANAIDE_TEMPERATURE"]),
        "temperature": int(environment["LEANAIDE_TEMPERATURE"]) / 10,
        "log_path": str(log_path),
        "command": command,
    }
    state_path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    deadline = time.monotonic() + args.startup_timeout
    while args.wait and time.monotonic() < deadline:
        status = server_status(state_dir, args.url)
        if status["status"] == "ready":
            print(json.dumps(status, indent=2, sort_keys=True))
            return 0
        if not status["process_alive"] or status["status"] == "failed":
            print(json.dumps(status, indent=2, sort_keys=True))
            return 1
        time.sleep(1)
    status = server_status(state_dir, args.url)
    print(json.dumps(status, indent=2, sort_keys=True))
    return 0 if not args.wait or status["status"] == "ready" else 1


def stop_server(args: argparse.Namespace) -> int:
    state_dir = args.state_dir.resolve()
    state_path, _ = _paths(state_dir)
    status = server_status(state_dir, args.url)
    pid = int(status.get("pid", 0) or 0)
    if not status["process_alive"]:
        state_path.unlink(missing_ok=True)
        print(json.dumps({**status, "status": "stopped"}, indent=2, sort_keys=True))
        return 0
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                       capture_output=True, timeout=args.stop_timeout, check=True,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        state_path.unlink(missing_ok=True)
        print(json.dumps({**status, "process_alive": False, "status": "stopped"},
                         indent=2, sort_keys=True))
        return 0
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    deadline = time.monotonic() + args.stop_timeout
    while _pid_alive(pid) and time.monotonic() < deadline:
        time.sleep(0.2)
    if _pid_alive(pid):
        os.kill(pid, signal.SIGKILL)
    state_path.unlink(missing_ok=True)
    print(json.dumps({**status, "process_alive": False, "status": "stopped"},
                     indent=2, sort_keys=True))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument("--state-dir", type=Path, default=DEFAULT_STATE_DIR)
    parser.add_argument("--url", default=DEFAULT_URL)
    subparsers = parser.add_subparsers(dest="command", required=True)
    start = subparsers.add_parser("start")
    start.add_argument("--leanaide-repo", type=Path,
                       default=REPO_ROOT / ".external-tools" / "LeanAide")
    start.add_argument("--api-port", type=int, default=7654)
    start.add_argument("--proxy-port", type=int, default=8765)
    start.add_argument(
        "--provider", choices=("openai", "claude_vertex"),
        default=os.environ.get("VCG_LLM_PROVIDER", "openai"),
    )
    start.add_argument("--model", default=None)
    start.add_argument("--candidates", type=int, default=4)
    start.add_argument("--temperature-tenths", type=int, default=4)
    start.add_argument("--startup-timeout", type=float, default=1800)
    start.add_argument("--no-wait", action="store_false", dest="wait")
    start.set_defaults(func=start_server, wait=True)
    status = subparsers.add_parser("status")
    status.set_defaults(func=lambda args: (
        print(json.dumps(server_status(args.state_dir.resolve(), args.url),
                         indent=2, sort_keys=True)) or 0
    ))
    stop = subparsers.add_parser("stop")
    stop.add_argument("--stop-timeout", type=float, default=20)
    stop.set_defaults(func=stop_server)
    logs = subparsers.add_parser("logs")
    logs.set_defaults(func=lambda args: (print(_paths(args.state_dir.resolve())[1]) or 0))
    return parser


def main() -> int:
    args = build_parser().parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
