from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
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
from vcg_benchmark.metrics.lean.specgen import (
    LEAN_METRIC_NAMES,
    SIGNAL_COVERAGE_GTED_THRESHOLD,
    _gted_equivalent,
    _signal_coverage_cell,
    compute_lean_metrics,
)
from vcg_benchmark.metrics.lean.adapters.mathesis import run_mathesis_leanscorer
from vcg_benchmark.metrics.lean.adapters.leaninteract import (
    BEqPlusResult,
    _as_theorem,
    _run_leaninteract_beq_plus_in_process,
    run_leaninteract_beq_plus,
)
from vcg_benchmark.tasks import EvalTask
from vcg_benchmark.metrics.lean.adapters.gted import (
    project_gted_statement,
    run_gted_library,
    standardize_lean_with_gted,
)


LEAN_REFERENCE = """def problem_spec
(impl : Nat â†’ Nat)
(x : Nat) :=
let spec (result : Nat) := result = x + 1
âˆƒ result, impl x = result âˆ§ spec result
"""


def lean_task(reference: str = LEAN_REFERENCE) -> EvalTask:
    return EvalTask.from_fields(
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

    def test_seeded_random_task_sampling_is_reproducible(self) -> None:
        first = load_tasks(backend="lean", sample_cases=20, random_seed=20260723)
        second = load_tasks(backend="lean", sample_cases=20, random_seed=20260723)
        different = load_tasks(backend="lean", sample_cases=20, random_seed=20260724)

        self.assertEqual([task.task_id for task in first], [task.task_id for task in second])
        self.assertNotEqual([task.task_id for task in first], [task.task_id for task in different])
        self.assertEqual(len({task.task_id for task in first}), 20)

    def test_normalization_strips_fences_and_comments(self) -> None:
        text = "```lean\ndef problem_spec := True\n```\n-- trailing"

        self.assertEqual(normalize_text(text), "def problem_spec := True")

    def test_extracts_def_and_theorem_declarations(self) -> None:
        source = """
import Std
def problem_spec (impl : Nat â†’ Nat) (x : Nat) := impl x = x + 1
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
            patch("vcg_benchmark.lean_session.shutil.which", return_value=None),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_gted_library",
                return_value=type("R", (), {"available": False, "metrics": {}, "reason": "test"})(),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_leaninteract_beq_plus",
                return_value=BEqPlusResult(False, {}, "test"),
            ),
        ):
            metrics = compute_metrics(lean_task(), AgentOutput(LEAN_REFERENCE))

        self.assertEqual(
            set(metrics),
            {*LEAN_METRIC_NAMES, "metric_details"},
        )
        self.assertIsNone(metrics["typecheck_ok"])
        self.assertIsNone(metrics["beq"])
        self.assertFalse(metrics["metric_details"]["beq"]["available"])
        self.assertFalse(metrics["metric_details"]["leanscorer"]["available"])
        self.assertEqual(metrics["signal_coverage_cell"], "unavailable")

    def test_empty_and_failed_lean_outputs_do_not_run_semantic_metrics(self) -> None:
        empty = compute_metrics(lean_task(), AgentOutput(""))
        failed = compute_metrics(lean_task(), AgentOutput("", error="agent timed out"))

        self.assertFalse(empty["typecheck_ok"])
        self.assertEqual(empty["metric_details"]["beq"]["reason"], "empty_prediction")
        self.assertIsNone(failed["typecheck_ok"])
        self.assertEqual(failed["metric_details"]["gted"]["reason"], "agent_error")

    def _fake_metric_command(self, tmp: str, name: str, payload: dict[str, object]) -> str:
        script = Path(tmp) / f"{name}.py"
        script.write_text(
            "import json, sys\n"
            "json.load(sys.stdin)\n"
            f"print(json.dumps({payload!r}))\n",
            encoding="utf-8",
        )
        return self._command(script)

    def _command(self, script: Path) -> str:
        args = [sys.executable, str(script)]
        return subprocess.list2cmdline(args) if os.name == "nt" else shlex.join(args)

    def test_lean_external_metric_adapters_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            beq_command = self._fake_metric_command(tmp, "beq", {"metrics": {"equivalent": True, "score": 1.0}})
            gted_command = self._fake_metric_command(tmp, "gted", {"metrics": {"distance": 0, "similarity": 1.0}})
            with patch("vcg_benchmark.lean_session.shutil.which", return_value=None):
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
        self.assertEqual(metrics["signal_coverage_cell"], "unavailable")
        self.assertEqual(
            metrics["metric_details"]["signal_coverage_cell"]["reason"],
            "typecheck_unavailable",
        )

    def test_signal_coverage_cells_match_paper_failure_strata(self) -> None:
        self.assertEqual(_signal_coverage_cell(True, True), "TS")
        self.assertEqual(_signal_coverage_cell(False, True), "TO")
        self.assertEqual(_signal_coverage_cell(True, False), "SO")
        self.assertEqual(_signal_coverage_cell(False, False), "BF")
        self.assertEqual(_signal_coverage_cell(None, True), "unavailable")
        self.assertEqual(_signal_coverage_cell(True, None), "unavailable")

    def test_signal_coverage_uses_paper_gted_threshold(self) -> None:
        self.assertEqual(SIGNAL_COVERAGE_GTED_THRESHOLD, 0.5)
        self.assertFalse(_gted_equivalent(0.499999))
        self.assertTrue(_gted_equivalent(0.5))
        self.assertTrue(_gted_equivalent(1.0))
        self.assertIsNone(_gted_equivalent(None))
        self.assertIsNone(_gted_equivalent(-0.1))
        self.assertIsNone(_gted_equivalent(1.1))

    def test_signal_coverage_reuses_gted_result_not_beq(self) -> None:
        gted_result = types.SimpleNamespace(
            available=True,
            metrics={"similarity": 0.6},
            reason="",
        )
        with (
            patch(
                "vcg_benchmark.metrics.lean.specgen.analyze_lean",
                return_value=types.SimpleNamespace(compile_ok=True),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_leaninteract_beq_plus",
                return_value=BEqPlusResult(
                    True,
                    {"score": 0.0, "equivalent": False},
                    "",
                ),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_gted_library",
                return_value=gted_result,
            ) as run_gted,
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_mathesis_leanscorer",
                return_value=types.SimpleNamespace(
                    available=False,
                    metrics={},
                    reason="test",
                ),
            ),
        ):
            metrics = compute_lean_metrics(lean_task(), AgentOutput(LEAN_REFERENCE))

        run_gted.assert_called_once()
        self.assertEqual(metrics["beq"], 0.0)
        self.assertEqual(metrics["gted"], 0.6)
        self.assertEqual(metrics["signal_coverage_cell"], "TS")
        self.assertEqual(
            metrics["metric_details"]["signal_coverage_cell"]["raw"],
            {
                "semantic_judge": "gted",
                "gted_score": 0.6,
                "gted_threshold": 0.5,
                "semantic_equivalent": True,
                "typecheck_ok": True,
            },
        )

    def test_lean_metric_progress_reports_each_metric_start_and_value(self) -> None:
        events: list[tuple[str, str, object, int, int]] = []
        with (
            patch(
                "vcg_benchmark.metrics.lean.specgen.analyze_lean",
                return_value=types.SimpleNamespace(compile_ok=True),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_leaninteract_beq_plus",
                return_value=BEqPlusResult(True, {"score": 1.0, "equivalent": True}, ""),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_gted_library",
                return_value=types.SimpleNamespace(
                    available=True, metrics={"similarity": 0.75}, reason=""
                ),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_mathesis_leanscorer",
                return_value=types.SimpleNamespace(
                    available=True, metrics={"score": 0.5}, reason=""
                ),
            ),
        ):
            compute_lean_metrics(
                lean_task(),
                AgentOutput(LEAN_REFERENCE),
                progress=lambda *event: events.append(event),
            )

        starts = [event[1] for event in events if event[0] == "start"]
        completions = [event for event in events if event[0] == "complete"]
        self.assertEqual(starts, LEAN_METRIC_NAMES)
        self.assertEqual([event[1] for event in completions], LEAN_METRIC_NAMES)
        self.assertEqual([event[3] for event in completions], list(range(1, len(LEAN_METRIC_NAMES) + 1)))
        self.assertTrue(all(event[4] == len(LEAN_METRIC_NAMES) for event in events))
        values = {event[1]: event[2] for event in completions}
        self.assertEqual(values["typecheck_ok"], True)
        self.assertEqual(values["beq"], 1.0)
        self.assertEqual(values["gted"], 0.75)
        self.assertEqual(values["leanscorer"], 0.5)
        self.assertEqual(values["signal_coverage_cell"], "TS")

    def test_leanscorer_can_be_explicitly_disabled_without_calling_adapter(self) -> None:
        with (
            patch(
                "vcg_benchmark.metrics.lean.specgen.analyze_lean",
                return_value=types.SimpleNamespace(compile_ok=True),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_leaninteract_beq_plus",
                return_value=BEqPlusResult(True, {"score": 1.0}, ""),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_gted_library",
                return_value=types.SimpleNamespace(
                    available=True, metrics={"similarity": 0.75}, reason=""
                ),
            ),
            patch(
                "vcg_benchmark.metrics.lean.specgen.run_mathesis_leanscorer"
            ) as run_leanscorer,
        ):
            metrics = compute_lean_metrics(
                lean_task(),
                AgentOutput(LEAN_REFERENCE),
                disable_leanscorer=True,
            )

        run_leanscorer.assert_not_called()
        self.assertIsNone(metrics["leanscorer"])
        self.assertEqual(
            metrics["metric_details"]["leanscorer"]["reason"],
            "disabled_by_configuration",
        )

    def test_lean_external_metric_adapter_failure_modes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_json = Path(tmp) / "bad_json.py"
            bad_json.write_text("print('not json')\n", encoding="utf-8")
            failing = Path(tmp) / "failing.py"
            failing.write_text("import sys\nprint('bad', file=sys.stderr)\nsys.exit(2)\n", encoding="utf-8")
            with patch("vcg_benchmark.lean_session.shutil.which", return_value=None):
                metrics = compute_metrics(
                    lean_task(),
                    AgentOutput(LEAN_REFERENCE),
                    lean_beq_command="/missing/beq",
                    lean_gted_command=self._command(bad_json),
                    lean_leanscorer_command=self._command(failing),
                )

        self.assertIsNone(metrics["beq"])
        self.assertTrue(metrics["metric_details"]["beq"]["reason"].startswith("command_not_found"))
        self.assertIsNone(metrics["gted"])
        self.assertEqual(metrics["metric_details"]["gted"]["reason"], "malformed_json")
        self.assertIsNone(metrics["leanscorer"])
        self.assertEqual(metrics["metric_details"]["leanscorer"]["reason"], "bad")
        self.assertEqual(metrics["signal_coverage_cell"], "unavailable")

    def test_problem_spec_definition_is_converted_for_beq_plus(self) -> None:
        context, theorem = _as_theorem(
            "import Mathlib\n\ndef helper := 1\ndef problem_spec (x : Nat) := x + 1 > x",
            "candidate",
        )

        self.assertEqual(context, "import Mathlib\n\ndef helper := 1")
        self.assertEqual(theorem, "theorem candidate (x : Nat)  : x + 1 > x :=")

    def test_explicit_prop_definition_is_converted_for_beq_plus(self) -> None:
        context, theorem = _as_theorem(
            "-- helper\ndef helper (x : Nat) := x + 1\n\n"
            "def problem_spec\n  (x : Nat)\n  : Prop :=\n  helper x > x",
            "candidate",
        )
        self.assertIn("def helper", context)
        self.assertEqual(
            theorem,
            "theorem candidate\n  (x : Nat) : helper x > x :=",
        )

    def test_non_propositional_definition_is_rejected_for_beq_plus(self) -> None:
        with self.assertRaisesRegex(ValueError, "definition_result_is_not_prop:Nat"):
            _as_theorem("def problem_spec (x : Nat) : Nat := x + 1", "candidate")

    def test_beq_plus_uses_upstream_function(self) -> None:
        seen: dict[str, object] = {}

        def upstream(reference, prediction, header, server, timeout_per_proof, verbose):
            seen.update(
                reference=reference,
                prediction=prediction,
                header=header,
                timeout=timeout_per_proof,
            )
            return True

        with (
            patch("vcg_benchmark.metrics.lean.adapters.leaninteract.default_leaninteract_repo", return_value=Path("/repo")),
            patch("vcg_benchmark.metrics.lean.adapters.leaninteract.default_lean_workspace", return_value=Path("/lean")),
            patch("vcg_benchmark.metrics.lean.adapters.leaninteract._load_upstream_beq_plus", return_value=upstream),
            patch("lean_interact.LeanREPLConfig", return_value=object()),
            patch("lean_interact.LocalProject", return_value=object()),
            patch("lean_interact.AutoLeanServer", return_value=object()),
        ):
            result = _run_leaninteract_beq_plus_in_process(
                "def problem_spec (x : Nat) := x = x",
                "theorem generated (x : Nat) : x = x := by rfl",
                timeout_sec=12,
            )

        self.assertTrue(result.available)
        self.assertEqual(result.metrics["score"], 1.0)
        self.assertTrue(result.metrics["equivalent"])
        self.assertIn("theorem reference_spec", str(seen["reference"]))
        self.assertIn("import Mathlib", str(seen["header"]))
        self.assertEqual(seen["timeout"], 12)

    def test_beq_plus_library_failure_is_unavailable(self) -> None:
        with (
            patch("vcg_benchmark.metrics.lean.adapters.leaninteract.default_leaninteract_repo", return_value=Path("/repo")),
            patch("vcg_benchmark.metrics.lean.adapters.leaninteract.default_lean_workspace", return_value=Path("/lean")),
            patch("vcg_benchmark.metrics.lean.adapters.leaninteract._load_upstream_beq_plus", return_value=lambda *args: False),
            patch("lean_interact.LeanREPLConfig", side_effect=RuntimeError("broken")),
            patch("lean_interact.LocalProject", return_value=object()),
        ):
            result = _run_leaninteract_beq_plus_in_process(LEAN_REFERENCE, LEAN_REFERENCE)

        self.assertFalse(result.available)
        self.assertIn("RuntimeError:broken", result.reason)

    def test_beq_plus_identical_statements_are_deterministically_equivalent(self) -> None:
        source = "theorem identity_spec (n : Nat) : n = n := by rfl"
        result = run_leaninteract_beq_plus(source, source, timeout_sec=1)

        self.assertTrue(result.available)
        self.assertEqual(result.metrics["score"], 1.0)
        self.assertEqual(result.metrics["implementation"], "exact_normalized_match")

    def test_lean_metric_catalog_contains_symbolic_metrics(self) -> None:
        catalog_names = {definition.name for definition in metric_catalog("lean")}

        self.assertIn("beq", catalog_names)
        self.assertIn("gted", catalog_names)
        self.assertIn("leanscorer", catalog_names)
        self.assertNotIn("proofscore", catalog_names)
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
                    patch("vcg_benchmark.metrics.lean.adapters.mathesis.default_mathesis_repo", return_value=repo),
                    patch.dict(
                        "os.environ",
                        {
                            "VCG_LEANSCORER_PROVIDER": "vertex_claude",
                            "ANTHROPIC_DEFAULT_SONNET_MODEL": "claude-test-model",
                        },
                        clear=False,
                    ),
                    patch(
                        "vcg_benchmark.metrics.lean.adapters.mathesis._call_vertex_claude",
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

    def test_mathesis_leanscorer_does_not_infer_llm_judge_from_ambient_cloud_env(self) -> None:
        with (
            patch("vcg_benchmark.metrics.lean.adapters.mathesis.default_mathesis_repo", return_value=Path("/repo")),
            patch.dict(
                "os.environ",
                {
                    "VCG_LEANSCORER_PROVIDER": "",
                    "VCG_LEANSCORER_API_KEY": "",
                    "VCG_LEANSCORER_BASE_URL": "",
                    "VCG_LEANSCORER_MODEL": "",
                    "GOOGLE_CLOUD_PROJECT": "ambient-project",
                    "ANTHROPIC_VERTEX_PROJECT_ID": "ambient-project",
                },
                clear=False,
            ),
        ):
            result = run_mathesis_leanscorer("input", "prediction")

        self.assertFalse(result.available)
        self.assertEqual(result.reason, "missing_leanscorer_api_configuration")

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
                with patch("vcg_benchmark.metrics.lean.adapters.gted.default_gted_repo", return_value=repo):
                    result = standardize_lean_with_gted("theorem th_name (x y : Nat) : x = y := by sorry")
            finally:
                if old_utils is None:
                    sys.modules.pop("utils", None)
                else:
                    sys.modules["utils"] = old_utils

        self.assertTrue(result.available)
        self.assertIn("(x : Nat) (y : Nat)", result.normalized or "")
        self.assertEqual(seen["headers"], ["import Mathlib"])
        self.assertEqual(
            seen["statements"],
            ["theorem gted_statement (x y : Nat) : x = y := by sorry"],
        )

    def test_gted_projects_problem_spec_body_to_theorem_deterministically(self) -> None:
        projection = project_gted_statement(
            """import Mathlib

def helper (x : Nat) := x + 1

def problem_spec
    (impl : Nat â†’ Nat)
    (x : Nat) : Prop :=
  let result := impl x
  result = helper x

def unrelated_afterward : Nat := 42
""",
            theorem_name="gted_candidate",
        )

        self.assertTrue(projection.available)
        self.assertEqual(projection.source_name, "problem_spec")
        self.assertEqual(projection.selection, "named_problem_spec")
        self.assertIn("def helper (x : Nat) := x + 1", projection.header)
        self.assertNotIn("unrelated_afterward", projection.header)
        self.assertIn("theorem gted_candidate", projection.theorem)
        self.assertIn("(impl : Nat â†’ Nat)", projection.theorem)
        self.assertIn("let result := impl x", projection.theorem)
        self.assertIn("result = helper x", projection.theorem)
        self.assertNotIn(": Prop : (", projection.theorem)
        self.assertNotIn("unrelated_afterward", projection.theorem)

    def test_gted_projects_inferred_prop_definition_and_keeps_grouped_types(self) -> None:
        projection = project_gted_statement(
            "def problem_spec (x y : Nat) := x + y = y + x",
            theorem_name="gted_reference",
        )

        self.assertTrue(projection.available)
        self.assertEqual(
            projection.theorem,
            "theorem gted_reference (x y : Nat) : (x + y = y + x) := by sorry",
        )

    def test_gted_rejects_explicit_non_prop_definition(self) -> None:
        projection = project_gted_statement(
            "def result (xs : List Nat) : Nat := xs.length",
            theorem_name="gted_candidate",
        )

        self.assertFalse(projection.available)
        self.assertEqual(projection.reason, "definition_result_is_not_prop:Nat")

    def test_gted_rejects_ambiguous_definition_only_artifact(self) -> None:
        projection = project_gted_statement(
            "def helper : Nat := 1\n\ndef result : Nat := 2",
            theorem_name="gted_candidate",
        )

        self.assertFalse(projection.available)
        self.assertEqual(projection.reason, "ambiguous_definition_only_artifact")

    def test_gted_library_enforces_wall_clock_timeout(self) -> None:
        process = type(
            "Process",
            (),
            {
                "pid": 123,
                "returncode": None,
                "communicate": lambda self, *args, **kwargs: (
                    (_ for _ in ()).throw(subprocess.TimeoutExpired("gted", 2))
                    if kwargs.get("timeout") is not None
                    else ("", "")
                ),
            },
        )()
        with (
            patch("vcg_benchmark.metrics.lean.adapters.gted.default_gted_repo", return_value=Path("/repo")),
            patch("vcg_benchmark.metrics.lean.adapters.gted.subprocess.Popen", return_value=process),
            patch("vcg_benchmark.metrics.lean.adapters.gted.stop_process_tree") as stop,
            patch("vcg_benchmark.metrics.lean.adapters.gted.drain_stopped_process"),
        ):
            result = run_gted_library("reference", "prediction", timeout_sec=2)

        self.assertFalse(result.available)
        self.assertEqual(result.reason, "timeout_after_2_sec")
        stop.assert_called_once_with(process)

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
            self.assertTrue(any((workspace / name).is_file() for name in ("lakefile.toml", "lakefile.lean")))

    def test_explicit_invalid_lean_workspace_does_not_fall_back(self) -> None:
        analysis = analyze_lean(
            "def problem_spec := True",
            role="prediction",
            lean_workspace=Path("/definitely/missing/lean-workspace"),
        )

        self.assertIsNone(analysis.compile_ok)
        self.assertIn("invalid Lean workspace", analysis.skipped_reason)


if __name__ == "__main__":
    unittest.main()
