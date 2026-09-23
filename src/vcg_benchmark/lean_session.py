"""Persistent Lean LSP checking, isolated per worker and project.

One document is replaced on each check: imports can stay warm, but declarations
from a previous candidate are never appended to the next candidate. Completion
uses Lean's textDocument/waitForDiagnostics barrier, not a quiet-period heuristic.
"""
from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass
from functools import wraps
import json
import os
from pathlib import Path
from queue import Empty, Queue
import shutil
import subprocess
import tempfile
from threading import Lock, Thread, get_ident
import time
from typing import Any

from .processes import IS_WINDOWS, WindowsProcessJob, process_group_options, stop_process_tree


@dataclass(frozen=True)
class LeanResult:
    diagnostics: tuple[dict[str, Any], ...]
    elapsed_sec: float
    version: int

    @property
    def ok(self) -> bool:
        return not any(d.get("severity", 1) == 1 for d in self.diagnostics)


class LeanSession:
    """Own a Lean server. Use init/check/exit or a context manager.

    Initialization warms `header` with its own (longer) timeout. A check supplies
    a complete source file; it does not implicitly inherit header declarations.
    A timeout/crash discards the process tree; the next check initializes anew.
    Projects must already have their compiled dependencies installed.
    """

    def __init__(self, workspace: Path | None = None, *, command=None, env=None,
                 header: str = "import Mathlib\n", init_timeout_sec: float = 600,
                 timeout_sec: float = 30):
        self.workspace = Path(workspace).resolve() if workspace else None
        self.command = tuple(command) if command else self._command()
        self.env = dict(os.environ) if env is None else {**os.environ, **env}
        self.header = header
        self.init_timeout_sec = init_timeout_sec
        self.timeout_sec = timeout_sec
        self._lock = Lock()
        self._proc = None
        self._job = None
        self._temp = None
        self._request_id = 0
        self._version = 0
        self._source = ""
        self._diagnostics = ()
        self._threads = []
        self.starts = 0

    def _command(self):
        from .runtime import configure_local_runtime
        configure_local_runtime()
        if self.workspace is not None:
            if not any((self.workspace / n).is_file() for n in ("lakefile.lean", "lakefile.toml")):
                raise FileNotFoundError(f"invalid Lean workspace: {self.workspace}")
            lake = shutil.which("lake")
            if not lake:
                raise FileNotFoundError("lake not found for Lean workspace")
            return (lake, "env", "lean", "--server")
        lean = shutil.which("lean")
        if not lean:
            raise FileNotFoundError("lean/lake not found")
        return (lean, "--server")

    @property
    def pid(self):
        return self._proc.pid if self._proc else None

    @staticmethod
    def _read(stdout, messages):
        try:
            while True:
                headers = {}
                while True:
                    line = stdout.readline()
                    if not line:
                        raise EOFError("Lean server closed stdout")
                    if line in (b"\r\n", b"\n"):
                        break
                    key, value = line.decode("ascii").split(":", 1)
                    headers[key.lower()] = value.strip()
                size = int(headers["content-length"])
                if not 0 <= size <= 64 * 1024 * 1024:
                    raise ValueError("invalid LSP message size")
                payload = stdout.read(size)
                if len(payload) != size:
                    raise EOFError("truncated LSP message")
                messages.put(json.loads(payload))
        except Exception as exc:
            messages.put(exc)

    @staticmethod
    def _drain(stderr):
        # Drain continuously so a verbose child cannot block on a full pipe.
        while stderr.read(4096):
            pass

    def _send(self, method, params=None, *, request=False):
        message = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        if request:
            self._request_id += 1
            message["id"] = self._request_id
        self._write(message)
        return message.get("id")

    def _write(self, message):
        data = json.dumps(message, ensure_ascii=False).encode("utf-8")
        self._proc.stdin.write(f"Content-Length: {len(data)}\r\n\r\n".encode("ascii") + data)
        self._proc.stdin.flush()

    def _wait(self, request_id, deadline):
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Lean session timed out waiting for diagnostics")
            try:
                message = self._messages.get(timeout=remaining)
            except Empty as exc:
                raise TimeoutError("Lean session timed out waiting for diagnostics") from exc
            if isinstance(message, Exception):
                raise RuntimeError(str(message)) from message
            if message.get("id") == request_id and "method" not in message:
                if "error" in message:
                    raise RuntimeError(f"Lean LSP request failed: {message['error']}")
                return message.get("result")
            if message.get("method") == "textDocument/publishDiagnostics":
                params = message["params"]
                if params.get("uri") == self._uri and params.get("version") == self._version:
                    self._diagnostics = tuple(params.get("diagnostics", []))
            elif "method" in message and "id" in message:
                # Lean may ask for client configuration during initialization.
                result = ([None] * len(message.get("params", {}).get("items", []))
                          if message["method"] == "workspace/configuration" else None)
                self._write({"jsonrpc": "2.0", "id": message["id"], "result": result})

    def _check(self, source, timeout):
        started = time.monotonic()
        self._version += 1
        self._diagnostics = ()
        if self._version == 1:
            self._send("textDocument/didOpen", {
                "textDocument": {"uri": self._uri, "languageId": "lean4",
                                 "version": self._version, "text": source},
                "dependencyBuildMode": "never",
            })
        else:
            # Edit only the suffix. Keeping the import prefix unchanged allows
            # Lean's incremental elaborator to retain the imported environment.
            common = 0
            for old, new in zip(self._source.splitlines(keepends=True), source.splitlines(keepends=True)):
                if old != new:
                    break
                common += len(old)
            prefix = self._source[:common]
            start = {"line": prefix.count("\n"), "character": len(prefix.rsplit("\n", 1)[-1].encode("utf-16-le")) // 2}
            end = {"line": self._source.count("\n"), "character": len(self._source.rsplit("\n", 1)[-1].encode("utf-16-le")) // 2}
            self._send("textDocument/didChange", {
                "textDocument": {"uri": self._uri, "version": self._version},
                "contentChanges": [{"range": {"start": start, "end": end}, "text": source[common:]}],
            })
        self._source = source
        request_id = self._send("textDocument/waitForDiagnostics",
                                {"uri": self._uri, "version": self._version}, request=True)
        self._wait(request_id, started + timeout)
        return LeanResult(self._diagnostics, time.monotonic() - started, self._version)

    def _init(self):
        if self._proc is not None and self._proc.poll() is None:
            return
        self._stop()
        self._temp = tempfile.TemporaryDirectory(prefix="vcg-lean-session-")
        # Use a unique virtual file inside the project so Lake resolves imports.
        directory = self.workspace or Path(self._temp.name)
        self._uri = (directory / (Path(self._temp.name).name + ".lean")).as_uri()
        self._messages = Queue()
        self._version = 0
        self._source = ""
        self._proc = subprocess.Popen(self.command, cwd=self.workspace, env=self.env,
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, **process_group_options())
        if IS_WINDOWS:
            self._job = WindowsProcessJob(self._proc)
        self.starts += 1
        self._threads = [Thread(target=self._read, args=(self._proc.stdout, self._messages), daemon=True),
                         Thread(target=self._drain, args=(self._proc.stderr,), daemon=True)]
        for thread in self._threads:
            thread.start()
        request_id = self._send("initialize", {
            "processId": os.getpid(), "rootUri": directory.as_uri(),
            "capabilities": {"textDocument": {"publishDiagnostics": {"versionSupport": True}}},
        }, request=True)
        self._wait(request_id, time.monotonic() + self.init_timeout_sec)
        self._send("initialized", {})
        # Header errors are returned by subsequent full-source checks. They must
        # not be confused with transport failure or silently repaired/downloaded.
        self._check(self.header, self.init_timeout_sec)

    def init(self):
        with self._lock:
            try:
                self._init()
            except BaseException:
                self._stop()
                raise
        return self

    def check(self, source: str, *, timeout_sec: float | None = None) -> LeanResult:
        with self._lock:
            try:
                self._init()
                return self._check(source, self.timeout_sec if timeout_sec is None else timeout_sec)
            except BaseException:
                self._stop()
                raise

    def _stop(self):
        if self._proc is not None:
            if self._job is not None:
                self._job.close()
                self._job = None
                self._proc.wait(timeout=5)
            else:
                stop_process_tree(self._proc)
            for thread in self._threads:
                thread.join(timeout=2)
            for stream in (self._proc.stdin, self._proc.stdout, self._proc.stderr):
                stream.close()
            self._proc = None
        if self._temp is not None:
            self._temp.cleanup()
            self._temp = None

    def exit(self):
        with self._lock:
            if self._proc is not None and self._proc.poll() is None:
                try:
                    request_id = self._send("shutdown", request=True)
                    self._wait(request_id, time.monotonic() + 2)
                    self._send("exit")
                except (OSError, RuntimeError, TimeoutError):
                    pass
            self._stop()

    close = exit

    def __enter__(self):
        return self.init()

    def __exit__(self, *_):
        self.exit()


class LeanSessionPool:
    """Lazy sessions per executor thread and workspace; explicit run ownership."""
    def __init__(self, **session_options):
        self._sessions = {}
        self._lock = Lock()
        self._options = {"init_timeout_sec": float(os.environ.get("VCG_LEAN_INIT_TIMEOUT_SEC", "600")),
                         **session_options}

    def get(self, workspace):
        key = (get_ident(), str(Path(workspace).resolve()) if workspace else None)
        with self._lock:
            if key not in self._sessions:
                self._sessions[key] = LeanSession(workspace, header="import Mathlib\n" if workspace else "",
                                                  **self._options)
            return self._sessions[key]

    def exit(self):
        error = None
        try:
            for session in self._sessions.values():
                try:
                    session.exit()
                except Exception as exc:
                    error = error or exc
        finally:
            self._sessions.clear()
        if error is not None:
            raise error

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.exit()


_pool = ContextVar("lean_session_pool", default=None)


def current_session_pool():
    return _pool.get()


def bind_session_pool(pool):
    """ThreadPoolExecutor initializer: inherit this evaluation's pool."""
    _pool.set(pool)


def with_lean_sessions(function):
    """Give an evaluation run lazy sessions and finally-guaranteed cleanup."""
    @wraps(function)
    def wrapped(*args, **kwargs):
        pool = LeanSessionPool()
        token = _pool.set(pool)
        try:
            return function(*args, **kwargs)
        finally:
            try:
                pool.exit()
            finally:
                _pool.reset(token)
    return wrapped
