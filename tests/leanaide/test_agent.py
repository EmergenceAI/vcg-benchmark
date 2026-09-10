from __future__ import annotations

import importlib.util
from io import StringIO
import json
import os
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.lean import LeanAnalysis, LeanDiagnostic
from vcg_benchmark.leanaide_integration import recover_candidate


SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "leanaide_agent.py"
SPEC = importlib.util.spec_from_file_location("leanaide_agent", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
leanaide_agent = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(leanaide_agent)


class LeanAideAgentTests(TestCase):
    def setUp(self) -> None:
        # These exercise response mapping and repair, independently of an installed
        # compiler. Real elaboration is covered by the Lean integration checks.
        def analyze(text, **kwargs):
            diagnostics = ()
            if "missing" in text:
                diagnostics = (LeanDiagnostic(tool="lean", severity="error",
                    message="unknown identifier 'missing'", category="elaboration"),)
            return LeanAnalysis(role="prediction", raw_text=text, source_text=text,
                declarations=(), diagnostics=diagnostics,
                exit_code=1 if diagnostics else 0, lean_found=True)
        self.patch_recovery = patch.object(leanaide_agent, "recover_candidate",
            side_effect=lambda text: recover_candidate(text, analyzer=analyze))
        self.patch_recovery.start()
        self.addCleanup(self.patch_recovery.stop)

    def test_default_request_uses_definition_translation(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            payload = leanaide_agent.build_request({"input": "Every even natural is divisible by two."})

        self.assertEqual(payload["task"], "translate_def")
        self.assertIn("opaque function argument named `impl`", payload["definition_text"])
        self.assertIn("Every even natural is divisible by two.", payload["definition_text"])
        self.assertIn("source-language `float` values to `Rat`", payload["definition_text"])
        self.assertIn("exactly one definition named `problem_spec`", payload["definition_text"])
        self.assertIn("result type `Prop`", payload["definition_text"])
        self.assertIn("Do not use `List.get?`, `List.get!`", payload["definition_text"])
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
            {
                "result": "success",
                "definition_code": "def problem_spec (impl : Nat → Nat) : Prop := impl 0 = 0",
            },
            "translate_def",
        )

        self.assertIn("A sane group has cyclic proper normal subgroups.", request["definition_text"])
        self.assertTrue(output.startswith("def problem_spec"))

    def test_unicode_nat_alias_is_canonicalized_for_validation(self) -> None:
        output = leanaide_agent.extract_output(
            {
                "result": "success",
                "definition_code": (
                    "def problem_spec (impl : ℕ → ℕ) (N : ℕ) : Prop := "
                    "let r := impl N; r * r ≤ N"
                ),
            },
            "translate_def",
        )
        self.assertIn("impl : Nat → Nat", output)
        self.assertNotIn("ℕ", output)

    def test_successful_definition_is_still_strictly_validated(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "failed benchmark validation"):
            leanaide_agent.extract_output(
                {
                    "result": "success",
                    "definition_code": (
                        "def problem_spec (impl : Nat → Nat) : Prop := by sorry"
                    ),
                },
                "translate_def",
            )

    def test_definition_mode_does_not_promote_invalid_unparsed_candidate(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "translation failed"):
            leanaide_agent.extract_output(
                {
                    "result": "failure",
                    "outputs": [{"unparsed": {"text": "def problem_spec : Prop := True", "parseError": "bad"}}],
                },
                "translate_def",
            )

    def test_definition_mode_does_not_promote_parser_rejected_candidate(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "translation failed"):
            leanaide_agent.extract_output(
                {
                    "result": "error",
                    "outputs": [{"parsed": {
                        "text": "def problem_spec (xs : List Int) : Prop := xs[0]? = some 1",
                        "cmdErrors": ["example elaboration error"],
                    }}],
                },
                "translate_def",
            )

    def test_failed_translation_becomes_agent_error(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "no translation found"):
            leanaide_agent.extract_output(
                {"result": "failure", "error": "no translation found"},
                "translate_thm_detailed",
            )

    def test_empty_provider_response_is_classified_and_not_successful(self) -> None:
        stdin = StringIO(json.dumps({
            "backend": "lean", "language": "lean4", "input": "Describe behavior.",
        }))
        stdout = StringIO()
        with (
            patch("sys.stdin", stdin),
            patch("sys.stdout", stdout),
            patch.object(
                leanaide_agent, "call_leanaide",
                return_value={"result": "failure", "outputs": []},
            ),
            patch.dict(os.environ, {"PATH": os.environ.get("PATH", "")}, clear=True),
        ):
            leanaide_agent.main()
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["output"], "")
        self.assertIn("empty_provider_response", result["error"])
        self.assertEqual(result["metadata"]["terminal_status"], "empty_provider_response")

    def test_successful_repair_does_not_crash_metadata_assembly(self) -> None:
        initial = {
            "result": "failure",
            "outputs": [{"parsed": {
                "text": "def problem_spec (impl : Nat → Nat) : Prop := missing",
                "cmdErrors": ["Unknown identifier `missing`"],
            }}],
            "received_candidate_count": 4,
        }
        repaired = {
            "result": "success",
            "definition_code": "def problem_spec (impl : Nat → Nat) : Prop := impl 0 = 0",
            "received_candidate_count": 4,
            "usage": {"output_tokens": 10},
        }
        stdin = StringIO(json.dumps({
            "backend": "lean", "language": "lean4", "input": "Describe behavior.",
        }))
        stdout = StringIO()
        with (
            patch("sys.stdin", stdin),
            patch("sys.stdout", stdout),
            patch.object(leanaide_agent, "call_leanaide", side_effect=[initial, repaired]) as call,
            patch.dict(os.environ, {"PATH": os.environ.get("PATH", "")}, clear=True),
        ):
            leanaide_agent.main()
        result = json.loads(stdout.getvalue())
        self.assertEqual(result["error"] if "error" in result else "", "")
        self.assertIn("def problem_spec", result["output"])
        self.assertEqual(result["metadata"]["repair_count"], 1)
        self.assertEqual(result["metadata"]["leanaide_result"], "success")
        repair_prompt = call.call_args_list[1].args[0]["definition_text"]
        self.assertIn("unknown identifier 'missing'", repair_prompt.lower())

    def test_invalid_provider_success_gets_one_repair_round(self) -> None:
        invalid_success = {
            "result": "success",
            "definition_code": "def problem_spec (impl : Nat → Nat) : Prop := by sorry",
            "received_candidate_count": 4,
        }
        repaired = {
            "result": "success",
            "definition_code": "def problem_spec (impl : Nat → Nat) : Prop := impl 0 = 0",
            "received_candidate_count": 4,
        }
        stdin = StringIO(json.dumps({
            "backend": "lean", "language": "lean4", "input": "Describe behavior.",
        }))
        stdout = StringIO()
        with (
            patch("sys.stdin", stdin),
            patch("sys.stdout", stdout),
            patch.object(
                leanaide_agent, "call_leanaide", side_effect=[invalid_success, repaired]
            ) as call,
            patch.dict(os.environ, {"PATH": os.environ.get("PATH", "")}, clear=True),
        ):
            leanaide_agent.main()
        result = json.loads(stdout.getvalue())
        self.assertIn("def problem_spec", result["output"])
        self.assertEqual(result["metadata"]["repair_count"], 1)
        self.assertIn("forbidden command or placeholder", call.call_args_list[1].args[0]["definition_text"])

    def test_actual_lean_dataset_task_maps_to_agent_output(self) -> None:
        task = load_tasks(backend="lean", max_cases=1)[0]
        response = {
            "result": "success",
            "definition_code": "def problem_spec (impl : Nat → Nat) : Prop := ∀ n, impl n = n",
        }
        stdin = StringIO(json.dumps(task.agent_task.to_json()))
        stdout = StringIO()
        with (
            patch("sys.stdin", stdin),
            patch("sys.stdout", stdout),
            patch.object(leanaide_agent, "call_leanaide", return_value=response) as call,
            patch.dict(os.environ, {"PATH": os.environ.get("PATH", "")}, clear=True),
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
