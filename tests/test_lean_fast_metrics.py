from __future__ import annotations

from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from vcg_benchmark.metrics.lean.fast import (
    logical_atom_f1,
    nonvacuity_analysis,
    normalized_exact_match,
    signature_f1,
)
from vcg_benchmark.metrics.lean.projection import project_specgen_artifact
from vcg_benchmark.metrics.lean.verina import (
    _candidate_source,
    _lean_literal,
    evaluate_verina_tests,
)
from vcg_benchmark.tasks import EvalTask


def verina_task() -> EvalTask:
    return EvalTask.from_fields(
        task_id="verina",
        input="Return x plus one.",
        reference="result == x + 1",
        language="lean4",
        stage="specgen",
        source_dataset="sunblaze-ucb/verina",
        source_split="train",
        source_id="1",
        task_family_id="family",
        license="mit",
        metadata={
            "signature": {
                "parameters": {"param_name": ["x"], "param_type": ["Nat"]},
                "return_type": "Nat",
            },
            "tests": {
                "input": ['{"x": 1}'],
                "expected": [[2]],
                "unexpected": [[1, 3]],
            },
        },
        backend="lean",
    )


class LeanFastMetricTests(unittest.TestCase):
    def test_normalized_exact_match_ignores_comments_fences_and_name(self) -> None:
        reference = "def expected (x : Nat) := x = 1"
        prediction = "```lean\n-- generated\ndef candidate (x : Nat) := x = 1\n```"
        self.assertTrue(normalized_exact_match(reference, prediction))

    def test_signature_and_logical_atom_f1_reward_partial_overlap(self) -> None:
        reference = "def a (x : Nat) (y : Nat) : Prop := x = y ∧ x > 0"
        prediction = "def b (x : Nat) : Prop := x > 0"
        self.assertGreater(signature_f1(reference, prediction), 0)
        self.assertLess(signature_f1(reference, prediction), 1)
        self.assertGreater(logical_atom_f1(reference, prediction), 0)
        self.assertLess(logical_atom_f1(reference, prediction), 1)

    def test_symbolic_metrics_ignore_declaration_and_binder_renaming(self) -> None:
        reference = "def expected (x y : Nat) : Prop := x = y ∧ x > 0"
        prediction = "def candidate (a b : Nat) : Prop := a = b ∧ a > 0"
        self.assertEqual(signature_f1(reference, prediction), 1.0)
        self.assertEqual(logical_atom_f1(reference, prediction), 1.0)

    def test_verina_projection_does_not_parse_behavioral_test_literals(self) -> None:
        task = verina_task()
        metadata = {
            **task.metadata,
            "signature": {
                "parameters": {"param_name": ["f"], "param_type": ["Int → Bool"]},
                "return_type": "Option Nat",
            },
            "tests": {"input": ["not needed by projection"]},
        }
        task = EvalTask(**{**task.__dict__, "metadata": metadata})
        projection = project_specgen_artifact(task, "result = none", role="reference")
        self.assertTrue(projection.available)
        self.assertIn("(f : Int → Bool)", projection.source)
        self.assertIn("(result : Option Nat)", projection.source)

    def test_nonvacuity_rejects_constants_placeholders_and_unused_binders(self) -> None:
        self.assertEqual(nonvacuity_analysis("def p : Prop := True")[0], False)
        self.assertEqual(nonvacuity_analysis("theorem p : True := by sorry")[0], False)
        ok, reasons = nonvacuity_analysis("def p (x : Nat) (y : Nat) := x = 1")
        self.assertFalse(ok)
        self.assertIn("unused_binders:y", reasons)

    @patch("vcg_benchmark.metrics.lean.verina.analyze_lean")
    def test_verina_pass_at_1_requires_all_positive_and_negative_tests(
        self, run: Mock
    ) -> None:
        run.return_value = SimpleNamespace(
            compile_ok=True,
            diagnostics=[SimpleNamespace(line=7, severity="information", message='"VCG_POS:0:true"\n"VCG_NEG:0:true"\n"VCG_NEG:1:false"')],
        )
        result = evaluate_verina_tests(
            verina_task(), "result == x + 1", lean_workspace=None, timeout_sec=10
        )
        self.assertEqual(result.positive_test_recall, 1.0)
        self.assertEqual(result.negative_test_rejection, 0.5)
        self.assertEqual(result.balanced_accuracy, 0.75)
        self.assertEqual(result.completeness_status, "proved")
        self.assertEqual(result.soundness_status, "refuted")
        self.assertEqual(result.pass_at_1, 0.0)
        evidence = result.details["negative_test_rejection"]["raw"]
        self.assertEqual(evidence["evidence_kind"], "finite_postcondition_tests")
        self.assertFalse(evidence["precondition_evaluated"])
        self.assertEqual(evidence["failed_positive_indices"], [])
        self.assertEqual(len(evidence["failed_negative_indices"]), 1)

    @patch("vcg_benchmark.metrics.lean.verina.analyze_lean")
    def test_evaluator_errors_and_missing_results_are_unknown(self, run):
        for ok, message, line in [(False, "unknown identifier", 2),
                                  (False, "failed to synthesize Decidable", 99),
                                  (True, '"VCG_POS:0:true"', 99)]:
            with self.subTest(message=message):
                run.return_value = SimpleNamespace(compile_ok=ok, diagnostics=[
                    SimpleNamespace(line=line, severity="error" if not ok else "information", message=message)])
                result = evaluate_verina_tests(verina_task(), "result = x + 1", lean_workspace=None, timeout_sec=10)
                self.assertIsNone(result.balanced_accuracy)
                self.assertEqual(result.soundness_status, "unavailable")

    def test_verina_accepts_lean_encoded_array_and_list_metadata(self) -> None:
        self.assertEqual(_lean_literal("#[1, -2]", "Array Int"), "#[1, -2]")
        self.assertEqual(_lean_literal("[1, -2]", "List Int"), "[1, -2]")
        self.assertEqual(_lean_literal(-2, "Int"), "(-2)")

    def test_verina_wraps_a_complete_generated_spec(self) -> None:
        source = _candidate_source(
            "def problem_spec (impl : Nat → Nat) (x : Nat) : Prop := impl x = x + 1",
            binders="(x : Nat)",
            parameter_names=["x"],
            parameter_types=["Nat"],
            return_type="Nat",
        )
        self.assertIn("def problem_spec", source)
        self.assertIn("def candidate", source)
        self.assertIn("problem_spec (fun (_ : Nat) => result) x", source)

    def test_verina_metrics_are_unavailable_without_metadata(self) -> None:
        task = verina_task()
        task = EvalTask(**{**task.__dict__, "metadata": {}})
        result = evaluate_verina_tests(
            task, "result == x + 1", lean_workspace=None, timeout_sec=10
        )
        self.assertIsNone(result.pass_at_1)
        self.assertEqual(result.soundness_status, "unavailable")
        self.assertEqual(
            result.details["verina_pass_at_1"]["reason"],
            "missing_verina_test_metadata",
        )


if __name__ == "__main__":
    unittest.main()
