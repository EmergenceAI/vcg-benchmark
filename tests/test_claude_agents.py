from __future__ import annotations

import importlib.util
from io import StringIO
import json
from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def load_script(name: str):
    path = ROOT / "scripts" / name
    spec = importlib.util.spec_from_file_location(name.removesuffix(".py"), path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dafny_agent = load_script("claude_vertex_agent.py")
lean_agent = load_script("claude_vertex_lean_agent.py")


class ClaudeAgentTests(TestCase):
    def test_dafny_agent_rejects_lean_and_empty_tasks(self) -> None:
        with self.assertRaisesRegex(ValueError, "backend='dafny'"):
            dafny_agent.validate_benchmark_task({"backend": "lean", "input": "x"})
        with self.assertRaisesRegex(ValueError, "empty input"):
            dafny_agent.validate_benchmark_task({"backend": "dafny", "input": ""})

    def test_lean_agent_rejects_dafny_and_empty_tasks(self) -> None:
        with self.assertRaisesRegex(ValueError, "backend='lean'"):
            lean_agent.validate_benchmark_task({"backend": "dafny", "input": "x"})
        with self.assertRaisesRegex(ValueError, "empty input"):
            lean_agent.validate_benchmark_task({"backend": "lean", "input": ""})

    def test_lean_agent_selects_proofgen_prompt(self) -> None:
        with patch("llm_provider.call_model_messages") as call:
            call.return_value = (
                "by rfl", {"output_tokens": 2}, {"status": "completed"}
            )
            output = lean_agent.call_claude("theorem t : True :=", stage="proofgen")
        self.assertEqual(output, "by rfl")
        messages = call.call_args.args[0]
        self.assertIn("proof generator", messages[0]["content"])
        self.assertIn("final target theorem", messages[1]["content"])

    def test_lean_agent_reads_runner_budget_outside_dataset_metadata(self) -> None:
        task = {
            "backend": "lean", "language": "lean4", "stage": "specgen",
            "input": "Return x.", "generation_max_tokens": 1234,
            "metadata": {"_generation_max_tokens": 9999},
        }
        stdout = StringIO()
        with patch("sys.stdin", StringIO(json.dumps(task))), \
             patch("sys.stdout", stdout), \
             patch.object(lean_agent, "call_claude_response", return_value={
                 "text": "def p := True", "raw_provider_response": {},
                 "usage": {}, "stop_reason": "completed",
             }) as call:
            lean_agent.main()
        self.assertEqual(call.call_args.kwargs["max_tokens"], 1234)
        self.assertEqual(json.loads(stdout.getvalue())["metadata"]["max_tokens"], 1234)
