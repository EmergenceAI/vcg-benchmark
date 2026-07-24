#!/usr/bin/env python3
"""Run LeanAide behind its HTTP API while routing chat calls to Claude Vertex.

This study helper deliberately disables LeanAide's retrieval prompts and asks
for one deterministic response.  It exposes the HTTP contract consumed by
``scripts/leanaide_agent.py`` on port 7654 and an internal OpenAI-compatible
chat-completions endpoint on port 8765.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


def _shutdown_signal(_signum: int, _frame: object) -> None:
    """Turn shell termination into normal cleanup through ``finally``."""
    raise KeyboardInterrupt


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, "").strip() or default


def _clean_model(value: str) -> str:
    value = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", value)
    return value.replace("[1m]", "").strip()


def _vertex_config() -> tuple[str, str, str]:
    project = _env("ANTHROPIC_VERTEX_PROJECT_ID", "aip-claude-code-dev")
    location = _env("ANTHROPIC_VERTEX_REGION") or _env(
        "ANTHROPIC_VERTEX_LOCATION", "us-east5"
    )
    model = _clean_model(
        _env("ANTHROPIC_DEFAULT_SONNET_MODEL")
        or _env("CLAUDE_VERTEX_MODEL", "claude-sonnet-4-5")
    )
    return project, location, model


def _access_token() -> str:
    token = _env("GOOGLE_OAUTH_ACCESS_TOKEN")
    if token:
        return token
    proc = subprocess.run(
        ["gcloud", "auth", "print-access-token"],
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout).strip())
    return proc.stdout.strip()


def _chat_content(payload: dict[str, Any]) -> str:
    project, location, model = _vertex_config()
    messages = payload.get("messages", [])
    systems = [
        str(message.get("content", ""))
        for message in messages
        if isinstance(message, dict) and message.get("role") == "system"
    ]
    turns = [
        {"role": message.get("role"), "content": message.get("content", "")}
        for message in messages
        if isinstance(message, dict) and message.get("role") in {"user", "assistant"}
    ]
    request_payload: dict[str, Any] = {
        "anthropic_version": "vertex-2023-10-16",
        "max_tokens": int(_env("LEANAIDE_VERTEX_MAX_TOKENS", "4096")),
        "temperature": float(payload.get("temperature", 0)),
        "messages": turns,
    }
    if systems:
        request_payload["system"] = "\n\n".join(systems)
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/"
        f"projects/{project}/locations/{location}/publishers/anthropic/"
        f"models/{model}:rawPredict"
    )
    request = urllib.request.Request(
        url,
        data=json.dumps(request_payload).encode(),
        headers={
            "Authorization": f"Bearer {_access_token()}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(
            request, timeout=float(_env("LEANAIDE_VERTEX_TIMEOUT_SEC", "180"))
        ) as response:
            result = json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")
        raise RuntimeError(f"Vertex HTTP {exc.code}: {body}") from exc
    return "\n".join(
        str(chunk.get("text", ""))
        for chunk in result.get("content", [])
        if isinstance(chunk, dict) and chunk.get("type") == "text"
    ).strip()


class _JsonHandler(BaseHTTPRequestHandler):
    server_version = "LeanAideStudy/1"

    def log_message(self, fmt: str, *args: object) -> None:
        print(f"[{self.server.server_port}] {fmt % args}", flush=True)

    def _send(self, status: int, payload: dict[str, Any]) -> None:
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        self._send(200, {"status": "ok"})


class VertexHandler(_JsonHandler):
    def do_POST(self) -> None:  # noqa: N802
        try:
            size = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(size))
            content = _chat_content(payload)
            if not content:
                raise RuntimeError("Vertex returned no text")
            self._send(
                200,
                {
                    "id": f"vertex-{time.time_ns()}",
                    "object": "chat.completion",
                    "created": int(time.time()),
                    "model": _vertex_config()[2],
                    "choices": [
                        {
                            "index": 0,
                            "message": {"role": "assistant", "content": content},
                            "finish_reason": "stop",
                        }
                    ],
                },
            )
        except Exception as exc:
            self._send(502, {"error": str(exc)})


class LeanAideHandler(_JsonHandler):
    def do_POST(self) -> None:  # noqa: N802
        try:
            size = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(size))
            server = self.server
            with server.process_lock:  # type: ignore[attr-defined]
                process = server.process  # type: ignore[attr-defined]
                if process.poll() is not None:
                    raise RuntimeError("LeanAide process exited unexpectedly")
                process.stdin.write(json.dumps(payload) + "\n")
                process.stdin.flush()
                line = process.stdout.readline()
            if not line:
                raise RuntimeError("LeanAide process returned no response")
            self._send(200, json.loads(line))
        except Exception as exc:
            self._send(502, {"result": "error", "error": str(exc)})


def _drain_stderr(process: subprocess.Popen[str]) -> None:
    assert process.stderr is not None
    for line in process.stderr:
        print(f"[LeanAide] {line.rstrip()}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--leanaide-repo", type=Path, required=True)
    parser.add_argument("--api-port", type=int, default=7654)
    parser.add_argument("--proxy-port", type=int, default=8765)
    args = parser.parse_args()
    signal.signal(signal.SIGINT, _shutdown_signal)
    signal.signal(signal.SIGTERM, _shutdown_signal)
    repo = args.leanaide_repo.resolve()
    model = _vertex_config()[2]

    proxy = ThreadingHTTPServer(("127.0.0.1", args.proxy_port), VertexHandler)
    threading.Thread(target=proxy.serve_forever, daemon=True).start()
    command = [
        "lake",
        "env",
        "lean",
        "--run",
        "leanaide_process.lean",
        "--prompts",
        "0",
        "--descriptions",
        "0",
        "--concise_descriptions",
        "0",
        "--num_responses",
        "1",
        "--temperature",
        "0",
        "--max_tokens",
        "4096",
        "--model",
        model,
        "--url",
        f"http://127.0.0.1:{args.proxy_port}/v1/chat/completions",
    ]
    process = subprocess.Popen(
        command,
        cwd=repo,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    threading.Thread(target=_drain_stderr, args=(process,), daemon=True).start()
    api = ThreadingHTTPServer(("127.0.0.1", args.api_port), LeanAideHandler)
    api.process = process  # type: ignore[attr-defined]
    api.process_lock = threading.Lock()  # type: ignore[attr-defined]
    print(
        f"LeanAide API listening on 127.0.0.1:{args.api_port}; "
        f"Claude Vertex proxy on 127.0.0.1:{args.proxy_port}; model={model}",
        flush=True,
    )
    try:
        api.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        api.server_close()
        proxy.shutdown()
        proxy.server_close()
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
