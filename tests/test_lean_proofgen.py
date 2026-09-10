from __future__ import annotations

from pathlib import Path
from unittest.mock import patch
import unittest

from vcg_benchmark.agents import AgentOutput
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.lean import LeanAnalysis
from vcg_benchmark.metrics.lean.proofgen import (
    assemble_proof_source,
    compute_lean_proofgen_metrics,
    estimate_pass_at_k,
    lean_token_count,
)
from vcg_benchmark.metrics import compute_metrics, metric_catalog, metric_names
from vcg_benchmark.tasks import EvalTask


def proof_task(reference: str = "by\n  rfl") -> EvalTask:
    return EvalTask.from_fields(
        task_id="proofgen:lean:test:1:0",
        input="theorem identity (n : Nat) : n = n :=",
        reference=reference,
        language="lean4",
        stage="proofgen",
        source_dataset="test",
        source_split="train",
        source_id="1",
        task_family_id="identity",
        license="mit",
        metadata={},
        backend="lean",
    )


def analysis(compile_ok: bool | None) -> LeanAnalysis:
    return LeanAnalysis(
        role="prediction",
        raw_text="",
        source_text="",
        declarations=(),
        diagnostics=(),
        exit_code=0 if compile_ok else 1 if compile_ok is False else None,
        lean_found=compile_ok is not None,
        skipped_reason="" if compile_ok is not None else "lean not found",
    )


class LeanProofGenMetricTests(unittest.TestCase):
    def test_loads_bundled_proofgen_rows(self) -> None:
        tasks = load_tasks(backend="lean", stage="proofgen", max_cases=5)
        self.assertEqual(len(tasks), 5)
        self.assertTrue(all(task.stage == "proofgen" for task in tasks))
        self.assertEqual(tasks[0].source_dataset, "amitayusht/clever")
        self.assertEqual(tasks[4].source_dataset, "maxRyeery/VeriSoftBench")

    def test_clever_reference_runs_through_metric_wrapper(self) -> None:
        task = load_tasks(backend="lean", stage="proofgen", max_cases=1)[0]
        with patch(
            "vcg_benchmark.metrics.lean.proofgen.analyze_lean",
            return_value=analysis(True),
        ) as checker:
            metrics = compute_metrics(task, AgentOutput(task.reference))
        assembled = checker.call_args.args[0]
        self.assertTrue(metrics["proof_valid"])
        self.assertTrue(assembled.startswith("import Mathlib"))
        self.assertNotIn(":= := by", assembled)

    def test_verisoft_reference_requires_its_repository_but_has_static_metrics(self) -> None:
        task = load_tasks(backend="lean", stage="proofgen", max_cases=5)[4]
        metrics = compute_metrics(task, AgentOutput(task.reference))
        self.assertIsNone(metrics["proof_valid"])
        self.assertGreater(metrics["proof_token_count"], 0)
        self.assertEqual(
            metrics["metric_details"]["proof_valid"]["reason"],
            f"missing_task_lean_workspace:{task.metadata['lean_root']}",
        )
        assembled = metrics["metric_details"]["proof_valid"]["raw"]["assembled_source"]
        self.assertNotIn(":= := by", assembled)

    def test_assembles_both_dataset_completion_shapes(self) -> None:
        context = "theorem t : True :="
        expected = f"import Mathlib\n\n{context} by trivial\n"
        self.assertEqual(assemble_proof_source(context, "by trivial"), expected)
        self.assertEqual(assemble_proof_source(context, ":= by trivial"), expected)

    def test_helper_lemmas_are_inserted_before_target(self) -> None:
        source = assemble_proof_source(
            "def context := True\n\ntheorem target : True :=",
            "lemma helper : True := by trivial\n\nby exact helper",
        )
        self.assertLess(source.index("lemma helper"), source.index("theorem target"))
        self.assertTrue(source.rstrip().endswith("by exact helper"))

    def test_token_count_ignores_comments_formatting_and_identifier_length(self) -> None:
        compact = "by\nhave x := 1\nexact x"
        formatted = "by\n  -- explanation\n  have a_very_long_identifier := 1\n  exact a_very_long_identifier"
        self.assertEqual(lean_token_count(compact), lean_token_count(formatted))

    def test_valid_reference_comparison_metrics(self) -> None:
        with patch(
            "vcg_benchmark.metrics.lean.proofgen.analyze_lean",
            return_value=analysis(True),
        ):
            metrics = compute_metrics(proof_task("by\n  simpa using rfl"), AgentOutput("by rfl"))
        self.assertTrue(metrics["proof_valid"])
        self.assertEqual(metrics["pass_at_1"], 1.0)
        self.assertTrue(metrics["no_proof_placeholders"])
        self.assertGreater(metrics["proof_token_reduction"], 0)

    def test_compiling_sorry_is_not_a_valid_proof(self) -> None:
        with patch(
            "vcg_benchmark.metrics.lean.proofgen.analyze_lean",
            return_value=analysis(True),
        ):
            metrics = compute_lean_proofgen_metrics(proof_task(), AgentOutput("by sorry"))
        self.assertFalse(metrics["proof_valid"])
        self.assertFalse(metrics["no_proof_placeholders"])
        self.assertIsNone(metrics["proof_token_reduction"])
        self.assertEqual(metrics["metric_details"]["proof_valid"]["reason"], "proof_escape_hatch")

    def test_missing_repository_environment_is_unavailable_but_static_metrics_remain(self) -> None:
        with patch(
            "vcg_benchmark.metrics.lean.proofgen.analyze_lean",
            return_value=analysis(None),
        ):
            metrics = compute_lean_proofgen_metrics(proof_task(), AgentOutput("by rfl"))
        self.assertIsNone(metrics["proof_valid"])
        self.assertGreater(metrics["proof_token_count"], 0)
        self.assertEqual(metrics["metric_details"]["proof_valid"]["reason"], "lean not found")

    def test_pass_at_k_estimator(self) -> None:
        self.assertEqual(estimate_pass_at_k(10, 0, 3), 0.0)
        self.assertEqual(estimate_pass_at_k(10, 8, 3), 1.0)
        self.assertAlmostEqual(estimate_pass_at_k(10, 2, 1), 0.2)

    def test_proofgen_catalog_and_names(self) -> None:
        names = metric_names("lean", "proofgen")
        catalog = {item.name for item in metric_catalog("lean", "proofgen")}
        self.assertEqual(set(names), catalog)
        self.assertNotIn("beq", names)


if __name__ == "__main__":
    unittest.main()
