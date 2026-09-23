from __future__ import annotations

import argparse
import importlib.util
import os
from pathlib import Path
import tempfile
import subprocess
import sys
from unittest import TestCase
from unittest.mock import Mock, patch


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "leanaide_server_ctl.py"
SPEC = importlib.util.spec_from_file_location("leanaide_server_ctl", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
server_ctl = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(server_ctl)


class LeanAideServerControlTests(TestCase):
    def test_native_liveness_query_preserves_running_process(self) -> None:
        process = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            self.assertTrue(server_ctl._pid_alive(process.pid))
            self.assertIsNone(process.poll())
        finally:
            process.terminate()
            process.wait(timeout=5)
        self.assertFalse(server_ctl._pid_alive(process.pid))

    def _start_args(self, state_dir: Path, *, wait: bool = False) -> argparse.Namespace:
        return argparse.Namespace(
            state_dir=state_dir,
            url="http://127.0.0.1:7654",
            leanaide_repo=Path(".external-tools/LeanAide"),
            api_port=7654,
            proxy_port=8765,
            model="test-model",
            candidates=4,
            temperature_tenths=4,
            startup_timeout=1,
            wait=wait,
        )

    def test_start_reuses_an_existing_ready_process(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            existing = {
                "pid": 123,
                "process_alive": True,
                "status": "ready",
            }
            with patch.object(server_ctl, "server_status", return_value=existing), \
                    patch.object(server_ctl.subprocess, "Popen") as popen:
                self.assertEqual(server_ctl.start_server(self._start_args(Path(temporary))), 0)
            popen.assert_not_called()

    def test_no_wait_start_detaches_and_records_process(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            state_dir = Path(temporary)
            stopped = {"pid": None, "process_alive": False, "status": "stopped"}
            starting = {"pid": 456, "process_alive": True, "status": "starting"}
            process = Mock(pid=456)
            with patch.dict(server_ctl.os.environ, {}, clear=True), \
                    patch.object(server_ctl, "server_status", side_effect=[stopped, starting]), \
                    patch.object(server_ctl.subprocess, "Popen", return_value=process) as popen:
                self.assertEqual(server_ctl.start_server(self._start_args(state_dir)), 0)

            if os.name == "nt":
                self.assertTrue(popen.call_args.kwargs["creationflags"] & subprocess.CREATE_NEW_PROCESS_GROUP)
            else:
                self.assertTrue(popen.call_args.kwargs["start_new_session"])
            self.assertEqual(popen.call_args.args[0][0], sys.executable)
            self.assertIs(popen.call_args.kwargs["stdin"], server_ctl.subprocess.DEVNULL)
            state = server_ctl._read_state(state_dir)
            self.assertEqual(state["pid"], 456)
            self.assertEqual(state["model"], "test-model")
            self.assertEqual(state["temperature"], 0.4)

    def test_stop_removes_stale_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            state_dir = Path(temporary)
            state_dir.mkdir(parents=True, exist_ok=True)
            state_path, _ = server_ctl._paths(state_dir)
            state_path.write_text('{"pid": 999}\n', encoding="utf-8")
            args = argparse.Namespace(
                state_dir=state_dir,
                url="http://127.0.0.1:7654",
                stop_timeout=0,
            )
            stale = {"pid": 999, "process_alive": False, "status": "stopped"}
            with patch.object(server_ctl, "server_status", return_value=stale):
                self.assertEqual(server_ctl.stop_server(args), 0)
            self.assertFalse(state_path.exists())
