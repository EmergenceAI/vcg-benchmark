"""Native subprocess integration checks and POSIX compatibility contracts."""

import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from vcg_benchmark import processes
from vcg_benchmark.metrics.external import run_external_metric
from vcg_benchmark.metrics.lean.batch import PersistentGTEDService


class ProcessTests(unittest.TestCase):
    def test_native_quoting_round_trip(self):
        args = [sys.executable, r"C:\folder with spaces\metric.py", "", 'a"b', "λ", "trailing\\"]
        command = subprocess.list2cmdline(args) if os.name == "nt" else shlex.join(args)
        self.assertEqual(processes.split_command(command), args)

    def test_posix_quoting_and_process_group_are_preserved(self):
        with patch.object(processes, "IS_WINDOWS", False):
            self.assertEqual(processes.split_command("'/a path/python' 'x y'"), ["/a path/python", "x y"])
            self.assertEqual(processes.process_group_options(), {"start_new_session": True})
            proc = Mock(pid=123)
            with (patch.object(processes.os, "killpg", create=True) as killpg,
                  patch.object(processes.signal, "SIGKILL", 9, create=True)):
                processes.stop_process_tree(proc)
            killpg.assert_called_once_with(123, signal.SIGKILL if hasattr(signal, "SIGKILL") else 9)

    def test_external_command_unicode_and_spaces(self):
        with tempfile.TemporaryDirectory(prefix="metric path ") as tmp:
            script = Path(tmp) / "metric worker.py"
            script.write_text(
                "import json,sys\n"
                "payload=json.load(sys.stdin)\n"
                "sys.stdout.buffer.write(json.dumps({'echo':payload['prediction']},ensure_ascii=False).encode('utf-8'))\n",
                encoding="utf-8",
            )
            args = [sys.executable, str(script)]
            command = subprocess.list2cmdline(args) if os.name == "nt" else shlex.join(args)
            result = run_external_metric(command=command, metric_name="echo", reference="",
                                         prediction="∀ x, λ ≤ x", timeout_sec=5)
            self.assertTrue(result.available, result.reason)
            self.assertEqual(result.metrics["echo"], "∀ x, λ ≤ x")

    def test_native_cleanup_stops_descendant(self):
        with tempfile.TemporaryDirectory() as tmp:
            heartbeat = Path(tmp) / "heartbeat"
            child = "import pathlib,time,sys\np=pathlib.Path(sys.argv[1])\nwhile True:\n p.write_text(str(time.time()))\n time.sleep(.05)"
            parent = "import subprocess,sys,time\nsubprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2]])\ntime.sleep(60)"
            proc = subprocess.Popen([sys.executable, "-c", parent, child, str(heartbeat)],
                                    **processes.process_group_options())
            try:
                deadline = time.monotonic() + 5
                while not heartbeat.exists() and time.monotonic() < deadline:
                    time.sleep(.05)
                self.assertTrue(heartbeat.exists(), "child did not start")
            finally:
                processes.stop_process_tree(proc)
            self.assertIsNotNone(proc.poll())
            # Windows may finish a pending filesystem write after taskkill exits.
            # Allow that write to settle, then detect continuing heartbeats.
            time.sleep(.2)
            before = heartbeat.read_text()
            time.sleep(.3)
            self.assertEqual(heartbeat.read_text(), before, "descendant survived cleanup")

    def test_persistent_worker_native_pipe_response(self):
        real_popen = subprocess.Popen
        worker = "import json,sys\nfor line in sys.stdin:\n print(json.dumps({'results': []}),flush=True)"
        def launch(_args, **kwargs):
            return real_popen([sys.executable, "-u", "-c", worker], **kwargs)
        with patch("vcg_benchmark.metrics.lean.batch.subprocess.Popen", side_effect=launch):
            service = PersistentGTEDService(timeout_sec=3, batch_size=1)
            # Restore Popen before cleanup, since taskkill also uses subprocess.
            service._start()
        try:
            self.assertEqual(service._request([]), [])
            self.assertEqual(service._request([]), [])
        finally:
            service._stop()

    def test_persistent_worker_timeout_restarts(self):
        real_popen = subprocess.Popen
        def launch(_args, **kwargs):
            return real_popen([sys.executable, "-c", "import time; time.sleep(60)"], **kwargs)
        service = PersistentGTEDService(timeout_sec=.1, batch_size=1)
        with patch("vcg_benchmark.metrics.lean.batch.subprocess.Popen", side_effect=launch):
            service._start()
        original = service._proc
        try:
            with patch.object(service, "_start") as restart:
                self.assertIsNone(service._request([]))
                self.assertEqual(restart.call_count, 2)
            self.assertIsNotNone(original.poll())
        finally:
            service._stop()
