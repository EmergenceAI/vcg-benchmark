from __future__ import annotations

import shutil
import unittest
from unittest.mock import patch

from vcg_benchmark.agents import AgentOutput
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.lean import (
    analyze_lean,
    annotations,
    classify_diagnostic,
    default_lean_workspace,
    extract_declarations,
    normalize_text,
)
from vcg_benchmark.metrics import compute_metrics
from vcg_benchmark.tasks import SpecGenTask


LEAN_REFERENCE = """def problem_spec
(impl : Nat → Nat)
(x : Nat) :=
let spec (result : Nat) := result = x + 1
∃ result, impl x = result ∧ spec result
"""


def lean_task(reference: str = LEAN_REFERENCE) -> SpecGenTask:
    return SpecGenTask(
        task_id="t",
        input="Return x plus one.",
        reference=reference,
        language="lean4",
        stage="specgen",
        source_dataset="test",
        source_split="train",
        source_id="1",
        task_family_id="family",
        license="mit",
        metadata={},
        backend="lean",
    )


class LeanTests(unittest.TestCase):
    def test_loads_lean_dataset(self) -> None:
        tasks = load_tasks(backend="lean", max_cases=2)

        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].backend, "lean")
        self.assertEqual(tasks[0].language, "lean4")
        self.assertTrue(tasks[0].input)
        self.assertTrue(tasks[0].reference)

    def test_normalization_strips_fences_and_comments(self) -> None:
        text = "```lean\ndef problem_spec := True\n```\n-- trailing"

        self.assertEqual(normalize_text(text), "def problem_spec := True")

    def test_extracts_def_and_theorem_declarations(self) -> None:
        source = """
import Std
def problem_spec (impl : Nat → Nat) (x : Nat) := impl x = x + 1
theorem solve_ok : True
"""

        declarations = extract_declarations(source)

        self.assertEqual([d.kind for d in declarations], ["def", "theorem"])
        self.assertEqual(declarations[0].name, "problem_spec")
        self.assertEqual(declarations[1].name, "solve_ok")

    def test_annotations_detect_placeholders_and_imports(self) -> None:
        ann = annotations(
            """
import Mathlib
noncomputable def x := 1
axiom trusted : True
opaque hidden : Nat
theorem unfinished : True
theorem bad : True := by sorry
theorem bad2 : True := by admit
"""
        )

        self.assertEqual(ann.import_count, 1)
        self.assertEqual(ann.axiom_count, 1)
        self.assertEqual(ann.opaque_count, 1)
        self.assertEqual(ann.noncomputable_count, 1)
        self.assertEqual(ann.sorry_count, 1)
        self.assertEqual(ann.admit_count, 1)
        self.assertGreaterEqual(ann.bodyless_theorem_count, 1)
        self.assertTrue(ann.uses_sorry_or_admit)

    def test_diagnostic_classification(self) -> None:
        self.assertEqual(classify_diagnostic("unknown module prefix 'Mathlib'", "error"), "import")
        self.assertEqual(classify_diagnostic("unexpected token '|'; expected term", "error"), "parse")
        self.assertEqual(classify_diagnostic("failed to synthesize OfNat", "error"), "elaboration")
        self.assertEqual(classify_diagnostic("application type mismatch", "error"), "type")
        self.assertEqual(classify_diagnostic("failed to prove termination", "error"), "termination")

    def test_lean_metric_exact_match_without_lean(self) -> None:
        with patch("vcg_benchmark.lean.shutil.which", return_value=None):
            metrics = compute_metrics(lean_task(), AgentOutput(LEAN_REFERENCE))

        self.assertTrue(metrics["raw_exact_match"])
        self.assertTrue(metrics["normalized_exact_match"])
        self.assertEqual(metrics["declaration_f1"], 1.0)
        self.assertIsNone(metrics["prediction_compile_ok"])

    def test_reference_import_failure_makes_prediction_tool_metric_unavailable(self) -> None:
        reference = "import Mathlib\n\ndef problem_spec := True\n"
        prediction = "def problem_spec := True\n"
        with patch("vcg_benchmark.lean.default_lean_workspace", return_value=None):
            metrics = compute_metrics(lean_task(reference), AgentOutput(prediction), timeout_sec=10)

        self.assertFalse(metrics["reference_import_ok"])
        self.assertIsNone(metrics["prediction_compile_ok"])
        self.assertEqual(metrics["declaration_f1"], 1.0)

    @unittest.skipUnless(shutil.which("lean"), "lean not installed")
    def test_lean_smoke_analysis(self) -> None:
        with patch("vcg_benchmark.lean.default_lean_workspace", return_value=None):
            analysis = analyze_lean("def problem_spec := True", role="prediction")

        self.assertTrue(analysis.compile_ok)
        self.assertTrue(analysis.import_ok)

    @unittest.skipUnless(shutil.which("lean"), "lean not installed")
    def test_lean_import_failure_is_diagnostic(self) -> None:
        with patch("vcg_benchmark.lean.default_lean_workspace", return_value=None):
            analysis = analyze_lean("import Mathlib\n\ndef problem_spec := True", role="prediction")

        self.assertFalse(analysis.import_ok)
        self.assertGreaterEqual(analysis.diagnostic_counts()["import"], 1)

    def test_global_lean_workspace_is_discovered_when_present(self) -> None:
        workspace = default_lean_workspace()
        if workspace is not None:
            self.assertTrue((workspace / "lakefile.toml").is_file())


if __name__ == "__main__":
    unittest.main()
