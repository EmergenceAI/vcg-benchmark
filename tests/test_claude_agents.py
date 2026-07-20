from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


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
        with (
            patch.object(lean_agent, "access_token", return_value="token"),
            patch.object(lean_agent.urllib.request, "urlopen") as urlopen,
        ):
            response = urlopen.return_value.__enter__.return_value
            response.read.return_value = b'{"content":[{"text":"by rfl"}]}'
            output = lean_agent.call_claude("theorem t : True :=", stage="proofgen")
        self.assertEqual(output, "by rfl")
        request = urlopen.call_args.args[0]
        payload = lean_agent.json.loads(request.data)
        self.assertIn("proof generator", payload["system"])
        self.assertIn("final target theorem", payload["messages"][0]["content"])
