"""Framed subprocess fixture for session lifecycle and diagnostic ordering tests."""
import json
from pathlib import Path
import subprocess
import sys
import time


def send(message):
    payload = json.dumps(message, ensure_ascii=False).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(payload)}\r\n\r\n".encode() + payload)
    sys.stdout.buffer.flush()


def offset(source, position):
    lines = source.splitlines(keepends=True)
    line = position["line"]
    prefix = "".join(lines[:line])
    text = lines[line] if line < len(lines) else ""
    chars = text.encode("utf-16-le")[:position["character"] * 2].decode("utf-16-le")
    return len(prefix) + len(chars)


source = ""
while True:
    line = sys.stdin.buffer.readline()
    if not line:
        break
    size = int(line.decode().split(":", 1)[1])
    assert sys.stdin.buffer.readline() == b"\r\n"
    message = json.loads(sys.stdin.buffer.read(size))
    method = message["method"]
    params = message.get("params", {})
    if method in ("initialize", "shutdown"):
        send({"jsonrpc": "2.0", "id": message["id"], "result": {}})
    elif method == "exit":
        break
    elif method == "textDocument/didOpen":
        assert params["dependencyBuildMode"] == "never"
        source = params["textDocument"]["text"]
    elif method == "textDocument/didChange":
        change = params["contentChanges"][0]
        start, end = change["range"]["start"], change["range"]["end"]
        source = source[:offset(source, start)] + change["text"] + source[offset(source, end):]
    elif method == "textDocument/waitForDiagnostics":
        if source.startswith("CHILD "):
            child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
            Path(source[6:]).write_text(str(child.pid))
            time.sleep(30)
        if "CRASH" in source:
            sys.exit(2)
        if "TIMEOUT" in source:
            time.sleep(30)
        diagnostic = {"severity": 1, "message": "late λ error", "range": {"start": {"line": 1, "character": 0}}}
        def notify(version, diagnostics):
            send({"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics",
                  "params": {"uri": params["uri"], "version": version, "diagnostics": diagnostics}})
        notify(params["version"] - 1, [diagnostic])
        notify(params["version"], [])
        if "BAD" in source:
            notify(params["version"], [diagnostic])
        send({"jsonrpc": "2.0", "id": message["id"], "result": {}})
