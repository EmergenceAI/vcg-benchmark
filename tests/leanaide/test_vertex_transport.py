from __future__ import annotations

import importlib.util
import io
from pathlib import Path
import threading
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "leanaide_vertex_server.py"
SPEC = importlib.util.spec_from_file_location("leanaide_vertex_server", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
leanaide_vertex_server = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(leanaide_vertex_server)


class FakeProcess:
    def __init__(self, stderr: str) -> None:
        self.stderr = io.StringIO(stderr)


class LeanAideVertexServerTests(unittest.TestCase):
    def test_global_and_regional_urls(self) -> None:
        self.assertEqual(
            leanaide_vertex_server._vertex_url("p", "global", "m"),
            "https://aiplatform.googleapis.com/v1/projects/p/locations/global/publishers/anthropic/models/m:rawPredict",
        )
        self.assertIn(
            "https://us-east5-aiplatform.googleapis.com/",
            leanaide_vertex_server._vertex_url("p", "us-east5", "m"),
        )

    def test_n_four_makes_four_ordered_independent_calls(self) -> None:
        calls = []

        def fake(payload):
            calls.append(payload)
            index = len(calls) - 1
            return f"candidate-{index}", {"output_tokens": index + 1}, "end_turn"

        choices, usage, stops, errors = leanaide_vertex_server._chat_choices(
            {"n": 4}, call=fake
        )
        self.assertEqual(len(calls), 4)
        self.assertEqual([choice["index"] for choice in choices], [0, 1, 2, 3])
        self.assertEqual(
            [choice["message"]["content"] for choice in choices],
            ["candidate-0", "candidate-1", "candidate-2", "candidate-3"],
        )
        self.assertEqual(usage["output_tokens"], 10)
        self.assertEqual(len(stops), 4)
        self.assertEqual(errors, [])

    def test_partial_provider_failure_preserves_choice_indices(self) -> None:
        count = 0

        def fake(_payload):
            nonlocal count
            index = count
            count += 1
            if index == 1:
                raise RuntimeError("rate limited")
            return f"candidate-{index}", {}, "end_turn"

        choices, _, _, errors = leanaide_vertex_server._chat_choices({"n": 3}, call=fake)
        self.assertEqual([choice["index"] for choice in choices], [0, 2])
        self.assertEqual(errors, [{"index": 1, "error": "rate limited"}])
    def test_stderr_readiness_message_marks_backend_ready(self) -> None:
        ready = threading.Event()
        process = FakeProcess(
            "loading Mathlib\n"
            "[leanaide.tasks.info] Server ready. Waiting for input...\n"
        )

        leanaide_vertex_server._drain_stderr(process, ready)

        self.assertTrue(ready.is_set())

    def test_unrelated_stderr_does_not_mark_backend_ready(self) -> None:
        ready = threading.Event()
        process = FakeProcess("loading Mathlib\n")

        leanaide_vertex_server._drain_stderr(process, ready)

        self.assertFalse(ready.is_set())

if __name__ == "__main__":
    unittest.main()
