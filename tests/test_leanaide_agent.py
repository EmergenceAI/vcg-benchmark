from __future__ import annotations

import importlib.util
from io import StringIO
import json
import os
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from vcg_benchmark.datasets import load_tasks


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "leanaide_agent.py"
SPEC = importlib.util.spec_from_file_location("leanaide_agent", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
leanaide_agent = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(leanaide_agent)


class LeanAideAgentTests(TestCase):
    def test_default_request_uses_definition_translation(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            payload = leanaide_agent.build_request({"input": "Every even natural is divisible by two."})

        self.assertEqual(payload["task"], "translate_def")
        self.assertIn("opaque function argument named `impl`", payload["definition_text"])
        self.assertIn("Every even natural is divisible by two.", payload["definition_text"])
        self.assertIn("source-language `float` values to `Rat`", payload["definition_text"])
        self.assertIn("exactly one definition named `problem_spec`", payload["definition_text"])
        self.assertIn("result type `Prop`", payload["definition_text"])
        self.assertIn("not `List.get!`", payload["definition_text"])
        self.assertNotIn("by sorry", payload["definition_text"])
        self.assertFalse(payload["fallback"])

    def test_theorem_prompt_is_endpoint_specific(self) -> None:
        with patch.dict(
            os.environ, {"LEANAIDE_API_TASK": "translate_thm_detailed"}, clear=True
        ):
            payload = leanaide_agent.build_request({"input": "Return whether n is even."})

        self.assertIn("suitable as the type of a theorem", payload["theorem_text"])
        self.assertNotIn("exactly one definition", payload["theorem_text"])
        self.assertEqual(payload["theorem_name"], "problem_spec")

    def test_legacy_prompt_style_is_available_for_comparison(self) -> None:
        with patch.dict(os.environ, {"LEANAIDE_PROMPT_STYLE": "legacy_v1"}, clear=True):
            payload = leanaide_agent.build_request({"input": "Return whether n is even."})

        self.assertIn("may use `by sorry` as its body", payload["definition_text"])

    def test_rejects_non_lean_and_empty_tasks(self) -> None:
        with self.assertRaisesRegex(ValueError, "backend='lean'"):
            leanaide_agent.validate_benchmark_task({"backend": "dafny", "input": "x"})
        with self.assertRaisesRegex(ValueError, "empty input"):
            leanaide_agent.validate_benchmark_task({"backend": "lean", "input": "  "})

    def test_detailed_response_extracts_complete_declaration(self) -> None:
        output = leanaide_agent.extract_output(
            {
                "result": "success",
                "theorem_code": "∀ n : Nat, Even n → 2 ∣ n",
                "theorem_statement": "theorem even_div_two : ∀ n : Nat, Even n → 2 ∣ n := by sorry",
            },
            "translate_thm_detailed",
        )

        self.assertTrue(output.startswith("theorem even_div_two"))
        self.assertIn("by sorry", output)

    def test_definition_mode_maps_input_and_output(self) -> None:
        with patch.dict(os.environ, {"LEANAIDE_API_TASK": "translate_def"}, clear=True):
            request = leanaide_agent.build_request({"input": "A sane group has cyclic proper normal subgroups."})
        output = leanaide_agent.extract_output(
            {"result": "success", "definition_code": "def Sane (G : Type) [Group G] : Prop := True"},
            "translate_def",
        )

        self.assertIn("A sane group has cyclic proper normal subgroups.", request["definition_text"])
        self.assertTrue(output.startswith("def Sane"))

    def test_definition_mode_preserves_unparsed_candidate(self) -> None:
        output = leanaide_agent.extract_output(
            {
                "result": "failure",
                "outputs": [{"unparsed": {"text": "def problem_spec : Prop := True", "parseError": "bad"}}],
            },
            "translate_def",
        )

        self.assertEqual(output, "def problem_spec : Prop := True")

    def test_failed_translation_becomes_agent_error(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "no translation found"):
            leanaide_agent.extract_output(
                {"result": "failure", "error": "no translation found"},
                "translate_thm_detailed",
            )

    def test_actual_lean_dataset_task_maps_to_agent_output(self) -> None:
        task = load_tasks(backend="lean", max_cases=1)[0]
        response = {
            "result": "success",
            "definition_code": "def problem_spec (impl : Nat → Nat) : Prop := ∀ n, impl n = n",
        }
        stdin = StringIO(json.dumps(task.to_json()))
        stdout = StringIO()
        with (
            patch("sys.stdin", stdin),
            patch("sys.stdout", stdout),
            patch.object(leanaide_agent, "call_leanaide", return_value=response) as call,
            patch.dict(os.environ, {}, clear=True),
        ):
            returncode = leanaide_agent.main()

        result = json.loads(stdout.getvalue())
        request = call.call_args.args[0]
        self.assertEqual(returncode, 0)
        self.assertEqual(result["output"], "def problem_spec (impl : Nat → Nat) : Prop := ∀ n, impl n = n")
        self.assertEqual(request["task"], "translate_def")
        self.assertIn(task.input, request["definition_text"])
        self.assertIn("opaque function argument named `impl`", request["definition_text"])
        self.assertEqual(result["metadata"]["agent"], "leanaide")
        self.assertTrue(result["metadata"]["statement_only"])
        self.assertFalse(result["metadata"]["proof_generation_requested"])
        self.assertEqual(result["metadata"]["input_adapter"], "opaque_impl_behavioral_spec_v1")
        self.assertEqual(result["metadata"]["prompt_style"], "endpoint_specific_v2")
