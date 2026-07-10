from __future__ import annotations

import json
import shutil
import sys
import tempfile
import types
import unittest
from pathlib import Path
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
from vcg_benchmark.metrics import compute_metrics, metric_catalog
from vcg_benchmark.mathesis_adapter import run_mathesis_leanscorer
from vcg_benchmark.tasks import SpecGenTask
from vcg_benchmark.gted_adapter import standardize_lean_with_gted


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

    def test_lean_metrics_are_paper_grounded_only(self) -> None:
        with (
            patch("vcg_benchmark.lean.shutil.which", return_value=None),
            patch(
                "vcg_benchmark.lean_metrics.run_gted_library",
                return_value=type("R", (), {"available": False, "metrics": {}, "reason": "test"})(),
            ),
        ):
            metrics = compute_metrics(lean_task(), AgentOutput(LEAN_REFERENCE))

        self.assertEqual(
            set(metrics),
            {
                "typecheck_ok",
                "beq",
                "gted",
                "leanscorer",
                "proofscore",
                "signal_coverage_cell",
                "metric_details",
            },
        )
        self.assertIsNone(metrics["typecheck_ok"])
        self.assertIsNone(metrics["beq"])
        self.assertFalse(metrics["metric_details"]["beq"]["available"])
        self.assertFalse(metrics["metric_details"]["leanscorer"]["available"])
        self.assertFalse(metrics["metric_details"]["proofscore"]["available"])
        self.assertEqual(metrics["signal_coverage_cell"], "unavailable")

    def _fake_metric_command(self, tmp: str, name: str, payload: dict[str, object]) -> str:
        script = Path(tmp) / f"{name}.py"
        script.write_text(
            "import json, sys\n"
            "json.load(sys.stdin)\n"
            f"print(json.dumps({payload!r}))\n",
            encoding="utf-8",
        )
        return f"{sys.executable} {script}"

    def test_lean_external_metric_adapters_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            beq_command = self._fake_metric_command(tmp, "beq", {"metrics": {"equivalent": True, "score": 1.0}})
            gted_command = self._fake_metric_command(tmp, "gted", {"metrics": {"distance": 0, "similarity": 1.0}})
            with patch("vcg_benchmark.lean.shutil.which", return_value=None):
                metrics = compute_metrics(
                    lean_task(),
                    AgentOutput(LEAN_REFERENCE),
                    lean_beq_command=beq_command,
                    lean_gted_command=gted_command,
                )

        self.assertEqual(metrics["beq"], 1.0)
        self.assertEqual(metrics["gted"], 1.0)
        self.assertTrue(metrics["metric_details"]["beq"]["available"])
        self.assertTrue(metrics["metric_details"]["gted"]["available"])
        self.assertEqual(metrics["signal_coverage_cell"], "TO")

    def test_lean_external_metric_adapter_failure_modes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_json = Path(tmp) / "bad_json.py"
            bad_json.write_text("print('not json')\n", encoding="utf-8")
            failing = Path(tmp) / "failing.py"
            failing.write_text("import sys\nprint('bad', file=sys.stderr)\nsys.exit(2)\n", encoding="utf-8")
            with patch("vcg_benchmark.lean.shutil.which", return_value=None):
                metrics = compute_metrics(
                    lean_task(),
                    AgentOutput(LEAN_REFERENCE),
                    lean_beq_command="/missing/beq",
                    lean_gted_command=f"{sys.executable} {bad_json}",
                    lean_leanscorer_command=f"{sys.executable} {failing}",
                )

        self.assertIsNone(metrics["beq"])
        self.assertTrue(metrics["metric_details"]["beq"]["reason"].startswith("command_not_found"))
        self.assertIsNone(metrics["gted"])
        self.assertEqual(metrics["metric_details"]["gted"]["reason"], "malformed_json")
        self.assertIsNone(metrics["leanscorer"])
        self.assertEqual(metrics["metric_details"]["leanscorer"]["reason"], "bad")
        self.assertIsNone(metrics["proofscore"])
        self.assertEqual(
            metrics["metric_details"]["proofscore"]["reason"],
            "missing_proof_dag_metadata",
        )
        self.assertEqual(metrics["signal_coverage_cell"], "unavailable")

    def test_lean_metric_catalog_contains_symbolic_metrics(self) -> None:
        catalog_names = {definition.name for definition in metric_catalog("lean")}

        self.assertIn("beq", catalog_names)
        self.assertIn("gted", catalog_names)
        self.assertIn("leanscorer", catalog_names)
        self.assertIn("proofscore", catalog_names)
        self.assertIn("signal_coverage_cell", catalog_names)

    def test_mathesis_leanscorer_can_use_vertex_claude_provider(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "leanscorer.py").write_text("", encoding="utf-8")
            leanscorer = types.ModuleType("leanscorer")
            seen: dict[str, object] = {}

            def process_question(input_text: str, prediction: str) -> dict[str, object]:
                seen["model"] = leanscorer.MODEL_NAME
                api_result = leanscorer.call_api("judge this", "unit")
                seen["api_result"] = api_result
                return {"lean_score": 0.5, "pass": False, "error": ""}

            leanscorer.process_question = process_question
            old_module = sys.modules.get("leanscorer")
            sys.modules["leanscorer"] = leanscorer
            try:
                with (
                    patch("vcg_benchmark.mathesis_adapter.default_mathesis_repo", return_value=repo),
                    patch.dict(
                        "os.environ",
                        {
                            "VCG_LEANSCORER_PROVIDER": "vertex_claude",
                            "ANTHROPIC_DEFAULT_SONNET_MODEL": "claude-test-model",
                        },
                        clear=False,
                    ),
                    patch(
                        "vcg_benchmark.mathesis_adapter._call_vertex_claude",
                        return_value={"response": '{"evaluation":[],"feedback":[]}', "usage": {}},
                    ),
                ):
                    result = run_mathesis_leanscorer("input", "prediction")
            finally:
                if old_module is None:
                    sys.modules.pop("leanscorer", None)
                else:
                    sys.modules["leanscorer"] = old_module

        self.assertTrue(result.available)
        self.assertEqual(result.metrics["score"], 0.5)
        self.assertEqual(seen["model"], "claude-test-model")
        self.assertEqual(seen["api_result"], {"response": '{"evaluation":[],"feedback":[]}', "usage": {}})

    def test_gted_standardization_adapter_uses_official_syntax_standardization(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "main.py").write_text("", encoding="utf-8")
            utils = types.ModuleType("utils")
            seen: dict[str, object] = {}

            def syntax_standardization(headers: list[str], statements: list[str]) -> list[str]:
                seen["headers"] = headers
                seen["statements"] = statements
                return ["theorem th_name (x : Nat) (y : Nat) : x = y := by sorry"]

            utils.syntax_standardization = syntax_standardization
            old_utils = sys.modules.get("utils")
            sys.modules["utils"] = utils
            try:
                with patch("vcg_benchmark.gted_adapter.default_gted_repo", return_value=repo):
                    result = standardize_lean_with_gted("theorem th_name (x y : Nat) : x = y := by sorry")
            finally:
                if old_utils is None:
                    sys.modules.pop("utils", None)
                else:
                    sys.modules["utils"] = old_utils

        self.assertTrue(result.available)
        self.assertIn("(x : Nat) (y : Nat)", result.normalized or "")
        self.assertEqual(seen["headers"], [""])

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
