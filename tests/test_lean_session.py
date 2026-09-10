from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

from vcg_benchmark.lean import analyze_lean
from vcg_benchmark.lean_session import (
    LeanSession, bind_session_pool, current_session_pool, with_lean_sessions,
)

FIXTURE = Path(__file__).parent / "fixtures/fake_lean_lsp.py"


def fake_session(*args, **kwargs):
    return LeanSession(command=[sys.executable, str(FIXTURE)], header="", init_timeout_sec=5)


class LeanSessionTests(unittest.TestCase):
    def test_reuses_process_waits_for_final_diagnostics_and_clears_old_errors(self):
        with fake_session() as session:
            pid = session.pid
            self.assertTrue(session.check("-- λ😀\ndef first := 1").ok)
            self.assertFalse(session.check("-- λ😀\nBAD").ok)
            self.assertTrue(session.check("-- λ😀\ndef second := 2").ok)
            self.assertTrue(session.check("-- λ😀\ndef second := 2").ok)
            self.assertEqual(session.pid, pid)
            self.assertEqual(session.starts, 1)
        self.assertIsNone(session.pid)
        session.exit()  # Idempotent.

    def test_timeout_kills_worker_and_next_check_restarts(self):
        with fake_session() as session:
            with self.assertRaises(TimeoutError):
                session.check("TIMEOUT", timeout_sec=0.1)
            self.assertIsNone(session.pid)
            self.assertTrue(session.check("def recovered := 1").ok)
            self.assertEqual(session.starts, 2)

    def test_crash_is_not_a_success_and_next_check_restarts(self):
        with fake_session() as session:
            with self.assertRaises(RuntimeError):
                session.check("CRASH")
            self.assertIsNone(session.pid)
            self.assertTrue(session.check("def recovered := 1").ok)

    @unittest.skipUnless(os.name == "nt", "Windows job-object regression")
    def test_timeout_terminates_descendant_holding_output_pipe(self):
        import ctypes
        from ctypes import wintypes
        with tempfile.TemporaryDirectory() as tmp, fake_session() as session:
            pid_file = Path(tmp) / "child.pid"
            with self.assertRaises(TimeoutError):
                session.check("CHILD " + str(pid_file), timeout_sec=1)
            pid = int(pid_file.read_text())
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
            kernel.OpenProcess.restype = wintypes.HANDLE
            kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
            kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
            handle = kernel.OpenProcess(0x100000, False, pid)  # SYNCHRONIZE
            if handle:
                try:
                    self.assertEqual(kernel.WaitForSingleObject(handle, 1000), 0)
                finally:
                    kernel.CloseHandle(handle)
            else:
                self.assertEqual(ctypes.get_last_error(), 87)  # Already reaped.

    def test_analysis_borrows_session_and_does_not_score_transport_failure(self):
        with fake_session() as session:
            bad = analyze_lean("BAD", role="prediction", session=session)
            self.assertFalse(bad.compile_ok)
            self.assertEqual(bad.diagnostics[0].line, 2)
            self.assertEqual(bad.diagnostics[0].message, "late λ error")
            unknown = analyze_lean("TIMEOUT", role="prediction", session=session, timeout_sec=0.1)
            self.assertIsNone(unknown.compile_ok)

    def test_run_scope_cleans_up_on_exception_and_threads_share_owner(self):
        sessions = []
        def factory(*args, **kwargs):
            session = fake_session()
            sessions.append(session)
            return session

        @with_lean_sessions
        def run():
            with ThreadPoolExecutor(max_workers=2, initializer=bind_session_pool,
                                    initargs=(current_session_pool(),)) as executor:
                results = list(executor.map(lambda _: analyze_lean("def x := 1", role="prediction"), range(4)))
                self.assertTrue(all(r.compile_ok for r in results))
            raise ValueError("callback failed")

        with patch("vcg_benchmark.lean_session.LeanSession", side_effect=factory):
            with self.assertRaisesRegex(ValueError, "callback failed"):
                run()
        self.assertTrue(sessions)
        self.assertLessEqual(len(sessions), 2)
        self.assertTrue(all(s.pid is None for s in sessions))
        self.assertIsNone(current_session_pool())


if __name__ == "__main__":
    unittest.main()
