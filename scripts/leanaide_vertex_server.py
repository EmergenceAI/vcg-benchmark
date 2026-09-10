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

_provider_events: list[dict[str, Any]] = []
_provider_events_lock = threading.Lock()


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


def _vertex_url(project: str, location: str, model: str) -> str:
    host = "aiplatform.googleapis.com" if location == "global" else f"{location}-aiplatform.googleapis.com"
    return (
        f"https://{host}/v1/projects/{project}/locations/{location}/"
        f"publishers/anthropic/models/{model}:rawPredict"
    )


def _chat_content(payload: dict[str, Any]) -> tuple[str, dict[str, Any], str]:
    from llm_provider import call_model_messages

    text, usage, raw = call_model_messages(
        [m for m in payload.get("messages", []) if isinstance(m, dict)],
        max_tokens=int(_env("LEANAIDE_MAX_OUTPUT_TOKENS", _env("LEANAIDE_VERTEX_MAX_TOKENS", "4096"))),
        temperature=float(payload.get("temperature", 0)),
    )
    stop_reason = str(raw.get("stop_reason") or raw.get("status") or "")
    return text, usage, stop_reason


def _chat_content_vertex_legacy(payload: dict[str, Any]) -> tuple[str, dict[str, Any], str]:
    """Retained direct Vertex implementation for compatibility and debugging."""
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
    url = _vertex_url(project, location, model)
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
    content = "\n".join(
        str(chunk.get("text", ""))
        for chunk in result.get("content", [])
        if isinstance(chunk, dict) and chunk.get("type") == "text"
    ).strip()
    return content, result.get("usage", {}), str(result.get("stop_reason", ""))


def _chat_choices(
    payload: dict[str, Any],
    call: Any = _chat_content,
) -> tuple[list[dict[str, Any]], dict[str, int], list[str], list[dict[str, Any]]]:
    """Issue every requested independent provider call in stable order."""
    requested = max(1, int(payload.get("n", 1)))
    choices, stop_reasons, errors = [], [], []
    usage_total: dict[str, int] = {}
    for index in range(requested):
        try:
            content, usage, stop_reason = call(payload)
            if not content:
                raise RuntimeError("Vertex returned no text")
            choices.append({
                "index": index,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "length" if stop_reason == "max_tokens" else "stop",
            })
            stop_reasons.append(stop_reason)
            for key, value in usage.items():
                if isinstance(value, int):
                    usage_total[key] = usage_total.get(key, 0) + value
        except Exception as exc:
            errors.append({"index": index, "error": str(exc)})
    return choices, usage_total, stop_reasons, errors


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
            requested = max(1, int(payload.get("n", 1)))
            choices, usage_total, stop_reasons, errors = _chat_choices(payload)
            if not choices:
                raise RuntimeError(f"all {requested} Vertex calls failed: {errors}")
            response_payload = {
                    "id": f"vertex-{time.time_ns()}",
                    "object": "chat.completion",
                    "created": int(time.time()),
                    "model": _vertex_config()[2],
                    "choices": choices,
                    "usage": usage_total,
                    "vertex_stop_reasons": stop_reasons,
                    "requested_candidate_count": requested,
                    "received_candidate_count": len(choices),
                    "provider_errors": errors,
                }
            with _provider_events_lock:
                _provider_events.append(response_payload)
            self._send(200, response_payload)
        except Exception as exc:
            self._send(502, {"error": str(exc)})


class LeanAideHandler(_JsonHandler):
    def do_GET(self) -> None:  # noqa: N802
        server = self.server
        process = server.process  # type: ignore[attr-defined]
        ready = server.ready_event  # type: ignore[attr-defined]
        returncode = process.poll()
        if returncode is not None:
            self._send(
                502,
                {
                    "status": "failed",
                    "error": f"LeanAide process exited with status {returncode}",
                },
            )
        elif not ready.is_set():
            self._send(503, {"status": "starting"})
        else:
            self._send(200, {"status": "ok"})

    def do_POST(self) -> None:  # noqa: N802
        try:
            size = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(size))
            server = self.server
            if not server.ready_event.is_set():  # type: ignore[attr-defined]
                raise RuntimeError("LeanAide process is still starting")
            with server.process_lock:  # type: ignore[attr-defined]
                with _provider_events_lock:
                    provider_event_start = len(_provider_events)
                process = server.process  # type: ignore[attr-defined]
                if process.poll() is not None:
                    raise RuntimeError("LeanAide process exited unexpectedly")
                process.stdin.write(json.dumps(payload) + "\n")
                process.stdin.flush()
                line = process.stdout.readline()
            if not line:
                raise RuntimeError("LeanAide process returned no response")
            response_payload = json.loads(line)
            with _provider_events_lock:
                provider_calls = _provider_events[provider_event_start:]
            if isinstance(response_payload, dict):
                response_payload["provider_calls"] = provider_calls
                response_payload["requested_candidate_count"] = sum(
                    int(call.get("requested_candidate_count", 0)) for call in provider_calls
                )
                response_payload["received_candidate_count"] = sum(
                    int(call.get("received_candidate_count", 0)) for call in provider_calls
                )
                usage: dict[str, int] = {}
                for call in provider_calls:
                    for key, value in call.get("usage", {}).items():
                        if isinstance(value, int):
                            usage[key] = usage.get(key, 0) + value
                response_payload["usage"] = usage
                response_payload["provider_stop_reasons"] = [
                    reason
                    for call in provider_calls
                    for reason in call.get("vertex_stop_reasons", [])
                ]
            self._send(200, response_payload)
        except Exception as exc:
            self._send(502, {"result": "error", "error": str(exc)})


def _drain_stderr(
    process: subprocess.Popen[str], ready_event: threading.Event
) -> None:
    assert process.stderr is not None
    for line in process.stderr:
        message = line.rstrip()
        print(f"[LeanAide] {message}", flush=True)
        if "Server ready. Waiting for input..." in message:
            ready_event.set()


def main() -> int:
    from vcg_benchmark.runtime import configure_local_runtime
    configure_local_runtime()
    parser = argparse.ArgumentParser()
    parser.add_argument("--leanaide-repo", type=Path, required=True)
    parser.add_argument("--api-port", type=int, default=7654)
    parser.add_argument("--proxy-port", type=int, default=8765)
    args = parser.parse_args()
    signal.signal(signal.SIGINT, _shutdown_signal)
    signal.signal(signal.SIGTERM, _shutdown_signal)
    repo = args.leanaide_repo.resolve()
    from llm_provider import model_name, provider_metadata_name

    model = model_name()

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
        _env("LEANAIDE_NUM_CANDIDATES", "4"),
        "--temperature",
        # LeanAide uses a Nat scaled by ten: 4 means provider temperature 0.4.
        _env("LEANAIDE_TEMPERATURE", "4"),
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
    ready_event = threading.Event()
    threading.Thread(
        target=_drain_stderr, args=(process, ready_event), daemon=True
    ).start()
    api = ThreadingHTTPServer(("127.0.0.1", args.api_port), LeanAideHandler)
    api.process = process  # type: ignore[attr-defined]
    api.process_lock = threading.Lock()  # type: ignore[attr-defined]
    api.ready_event = ready_event  # type: ignore[attr-defined]
    print(
        f"LeanAide API listening on 127.0.0.1:{args.api_port}; "
        f"{provider_metadata_name()} proxy on 127.0.0.1:{args.proxy_port}; model={model}",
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
