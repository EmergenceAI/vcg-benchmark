from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from vcg_benchmark.agents import AgentOutput, SubprocessAgent
from vcg_benchmark.cli import build_parser
from vcg_benchmark.dashboard import build_dashboard_payload, load_result_rows, write_dashboard
from vcg_benchmark.dafny import (
    analyze_dafny,
    classify_diagnostic,
    extract_declarations,
    hole_annotations,
    normalize_text,
)
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.metrics import compute_metrics, metric_catalog
from vcg_benchmark.reports import (
    AuthenticationError,
    BenchmarkResult,
    _aggregate_signal_coverage,
    is_authentication_error,
    run_benchmark,
    summarize_results,
)
from vcg_benchmark.tasks import AgentTask, EvalTask


REFERENCE = """method solve(x: int) returns (y: int)
  requires x >= 0
  ensures y == x + 1
{
  y := x + 1;
}
"""

EQUIV_REFERENCE = """method solve(x: int) returns (y: int)
  ensures y == x + 1
{
  y := x + 1;
}
"""


def task(reference: str = REFERENCE) -> EvalTask:
    return EvalTask.from_fields(
        task_id="t",
        input="Return x plus one.",
        reference=reference,
        language="dafny",
        stage="specgen",
        source_dataset="test",
        source_split="train",
        source_id="1",
        task_family_id="family",
        license="mit",
        metadata={},
    )


class CoreTests(unittest.TestCase):
    def test_authentication_error_detection_covers_vertex_and_gcloud_failures(self) -> None:
        self.assertTrue(
            is_authentication_error(
                "ERROR: (gcloud.auth.print-access-token) Reauthentication failed"
            )
        )
        self.assertTrue(is_authentication_error("Vertex HTTP 401: UNAUTHENTICATED"))
        self.assertFalse(is_authentication_error("generated Lean did not typecheck"))

    def test_run_aborts_on_auth_error_before_computing_metrics(self) -> None:
        class ExpiredAgent:
            name = "expired-agent"
            version = "test"

            def run(self, _task: AgentTask) -> AgentOutput:
                return AgentOutput(
                    output="",
                    error=(
                        "gcloud.auth.print-access-token: Reauthentication failed; "
                        "run gcloud auth login"
                    ),
                )

        with (
            tempfile.TemporaryDirectory() as tmp,
            patch("vcg_benchmark.reports.load_tasks", return_value=[task()]),
            patch("vcg_benchmark.reports.compute_metrics") as compute,
        ):
            with self.assertRaisesRegex(AuthenticationError, "aborting before metric computation"):
                run_benchmark(
                    agent=ExpiredAgent(),  # type: ignore[arg-type]
                    out_dir=Path(tmp),
                    abort_on_auth_error=True,
                    show_progress=False,
                )

        compute.assert_not_called()

    def test_loads_dafny_dataset(self) -> None:
        tasks = load_tasks(max_cases=2)

        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].stage, "specgen")
        self.assertEqual(tasks[0].language, "dafny")
        self.assertTrue(tasks[0].input)
        self.assertTrue(tasks[0].reference)

    def test_subprocess_agent_accepts_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "agent.py"
            script.write_text(
                "import json, sys\n"
                "task=json.load(sys.stdin)\n"
                "print(json.dumps({'output': task['input'], 'metadata': {'model': 'oracle'}}))\n",
                encoding="utf-8",
            )
            output = SubprocessAgent([sys.executable, str(script)]).run(task().agent_task)

        self.assertEqual(output.output, task().input)
        self.assertEqual(output.metadata["model"], "oracle")
        self.assertFalse(output.error)

    def test_subprocess_agent_accepts_raw_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "agent.py"
            script.write_text("print('method solve() {}')\n", encoding="utf-8")
            output = SubprocessAgent([sys.executable, str(script)]).run(task().agent_task)

        self.assertIn("method solve", output.output)

    def test_subprocess_agent_preserves_structured_provider_response(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "agent.py"
            script.write_text(
                "import json\n"
                "print(json.dumps({'output':'ok','raw_output':'wire text',"
                "'provider_response':{'choices':[{'index':0}]}}))\n",
                encoding="utf-8",
            )
            output = SubprocessAgent([sys.executable, str(script)]).run(task().agent_task)
        self.assertEqual(output.raw_output, "wire text")
        self.assertEqual(output.provider_response, {"choices": [{"index": 0}]})

    def test_normalization_strips_fences_and_comments(self) -> None:
        self.assertEqual(normalize_text("```dafny\nmethod M() {}\n```\n// x"), "method M() {}")

    def test_extracts_declarations_and_contracts(self) -> None:
        declarations = extract_declarations(REFERENCE)

        self.assertEqual(len(declarations), 1)
        self.assertEqual(declarations[0].name, "solve")
        self.assertEqual(declarations[0].requires, ("requires x >= 0",))
        self.assertEqual(declarations[0].ensures, ("ensures y == x + 1",))

    def test_hole_annotations(self) -> None:
        holes = hole_annotations("method M()\n  ensures true\n{\n  assume false;\n}\nlemma L()\n")

        self.assertEqual(holes.assume_count, 1)
        self.assertGreaterEqual(holes.bodyless_declaration_count, 1)

    def test_dafny_metrics_are_paper_grounded_only(self) -> None:
        with (
            patch("vcg_benchmark.dafny.shutil.which", return_value=None),
            patch("vcg_benchmark.metrics.dafny.adapters.veriequiv.shutil.which", return_value=None),
        ):
            metrics = compute_metrics(task(), AgentOutput(REFERENCE))

        self.assertEqual(
            set(metrics),
            {
                "typecheck_ok",
                "verify_ok",
                "equivalence_score",
                "metric_details",
            },
        )
        self.assertIsNone(metrics["typecheck_ok"])
        self.assertIsNone(metrics["verify_ok"])
        self.assertIsNone(metrics["equivalence_score"])
        self.assertEqual(
            metrics["metric_details"]["equivalence_score"]["reason"],
            "dafny_not_found",
        )

    def test_empty_and_failed_dafny_outputs_do_not_run_metrics(self) -> None:
        empty = compute_metrics(task(), AgentOutput(""))
        failed = compute_metrics(task(), AgentOutput("", error="agent timed out"))

        self.assertFalse(empty["typecheck_ok"])
        self.assertFalse(empty["verify_ok"])
        self.assertEqual(empty["metric_details"]["equivalence_score"]["reason"], "empty_prediction")
        self.assertIsNone(failed["typecheck_ok"])
        self.assertEqual(failed["metric_details"]["equivalence_score"]["reason"], "agent_error")

    @unittest.skipUnless(shutil.which("dafny"), "dafny not installed")
    def test_dafny_equivalence_score_uses_generated_artifact(self) -> None:
        metrics = compute_metrics(task(EQUIV_REFERENCE), AgentOutput(EQUIV_REFERENCE))

        self.assertTrue(metrics["verify_ok"])
        self.assertEqual(metrics["equivalence_score"], 1.0)
        self.assertTrue(metrics["metric_details"]["equivalence_score"]["available"])

    @unittest.skipUnless(shutil.which("dafny"), "dafny not installed")
    def test_dafny_typecheck_is_independent_from_verification(self) -> None:
        bad_proof = analyze_dafny(
            "method M() returns (x: int) ensures x == 2 { x := 1; }",
            role="prediction",
        )
        bad_type = analyze_dafny(
            "method M() returns (x: int) { x := missing + 1; }",
            role="prediction",
        )

        self.assertTrue(bad_proof.compile_ok)
        self.assertFalse(bad_proof.verify_ok)
        self.assertFalse(bad_type.compile_ok)
        self.assertFalse(bad_type.verify_ok)

    @unittest.skipUnless(shutil.which("dafny"), "dafny not installed")
    def test_dafny_equivalence_rejects_a_weaker_contract(self) -> None:
        weaker = """method solve(x: int) returns (y: int)
  ensures y >= x
{
  y := x + 1;
}
"""
        metrics = compute_metrics(task(weaker), AgentOutput(weaker))

        self.assertTrue(metrics["verify_ok"])
        self.assertEqual(metrics["equivalence_score"], 0.0)
        self.assertEqual(
            metrics["metric_details"]["equivalence_score"]["reason"],
            "reverse_verification_failed",
        )

    def test_metric_catalog_and_summary_metadata(self) -> None:
        catalog_names = {definition.name for definition in metric_catalog("dafny")}
        self.assertIn("equivalence_score", catalog_names)
        self.assertNotIn("vdr", catalog_names)
        self.assertNotIn("ensures_body_f1", catalog_names)

        result = BenchmarkResult(
            task_id="t",
            backend="dafny",
            language="dafny",
            source_dataset="test",
            source_split="train",
            source_id="1",
            task_family_id="family",
            prediction=REFERENCE,
            reference=REFERENCE,
            metrics={"typecheck_ok": True},
            agent={"name": "agent", "version": "v"},
        )
        summary = summarize_results([result])

        self.assertIn("metric_catalog", summary)
        self.assertIn("dafny", summary["metric_catalog"])

    def test_list_metrics_details_is_pretty_table(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["list-metrics", "--backend", "dafny", "--details"])

        with patch("sys.stdout", new_callable=StringIO) as stdout:
            args.func(args)

        output = stdout.getvalue()
        self.assertIn("SpecGen metrics (dafny)", output)
        self.assertIn("Typecheck Rate", output)
        self.assertIn("Metric", output)
        self.assertIn("Availability", output)
        self.assertIn("equivalence_score", output)
        self.assertNotIn("ensures_body_f1", output)

    def test_dashboard_payload_and_static_html(self) -> None:
        rows = [
            {
                "backend": "dafny",
                "source_dataset": "test",
                "agent": {"name": "clever", "version": "v1", "model": "gpt-5.6-sol"},
                "metrics": {
                    "typecheck_ok": True,
                    "gted": 0.5,
                    "signal_coverage_cell": "TS",
                },
            },
            {
                "backend": "dafny",
                "source_dataset": "test",
                "agent": {"name": "clever", "version": "v1", "model": "gpt-5.6-sol"},
                "metrics": {
                    "typecheck_ok": False,
                    "gted": 1.0,
                    "signal_coverage_cell": "SO",
                },
            },
        ]
        payload = build_dashboard_payload(rows)

        self.assertEqual(payload["row_count"], 2)
        self.assertEqual(payload["groups"][0]["count"], 2)
        self.assertIn("gted", payload["table_columns"])
        self.assertEqual(payload["table_rows"][0]["metrics"]["typecheck_ok"], 0.5)
        self.assertEqual(
            payload["table_rows"][0]["metrics"]["signal_coverage_cell"],
            {"TS": 1, "SO": 1},
        )
        self.assertEqual(payload["metrics"][0]["series"][0]["agent"], "clever")
        self.assertEqual(payload["agents"][0]["name"], "clever")
        self.assertEqual(payload["agents"][0]["abbreviation"], "CLEVER")
        self.assertEqual(payload["agents"][0]["model_label"], "GPT-5.6 Sol")
        self.assertIn("SpecGeneratorTool", payload["agents"][0]["description"])
        self.assertTrue(payload["agents"][0]["description"])
        metric_types = {metric["name"]: metric["type"] for metric in payload["metrics"]}
        metric_directions = {metric["name"]: metric["direction"] for metric in payload["metrics"]}
        metric_groups = {metric["name"]: metric["id"] for metric in payload["metrics"]}
        self.assertEqual(metric_types["typecheck_ok"], "boolean")
        self.assertEqual(metric_types["gted"], "numeric")
        self.assertEqual(metric_types["signal_coverage_cell"], "categorical")
        self.assertEqual(metric_directions["gted"], "higher")
        self.assertEqual(metric_directions["typecheck_ok"], "")
        self.assertEqual(metric_groups["typecheck_ok"], "compiler")
        self.assertEqual(metric_groups["signal_coverage_cell"], "signal_coverage")
        self.assertEqual(metric_groups["gted"], "gted")

        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp) / "run"
            run_dir.mkdir()
            result_path = run_dir / "results.jsonl"
            result_path.write_text(
                "\n".join(json.dumps(row) for row in rows) + "\n",
                encoding="utf-8",
            )
            loaded = load_result_rows([run_dir])
            html_path = write_dashboard(result_paths=[run_dir], out_dir=Path(tmp) / "dashboard")

            self.assertEqual(len(loaded), 2)
            self.assertTrue(html_path.is_file())
            html = html_path.read_text(encoding="utf-8")
            self.assertIn("Lean SpecGen evaluation", html)
            self.assertIn("metrics-grid", html)
            self.assertIn("Comparison table", html)
            self.assertIn("table-panel", html)
            self.assertIn("comparison-body", html)
            self.assertIn("payload.table_columns", html)
            self.assertIn("drawViolinSvg", html)
            self.assertIn("drawPercentages", html)
            self.assertIn("metric-group-heading", html)
            self.assertIn("agent-key-grid", html)
            self.assertIn("colorWheel", html)
            self.assertIn("agentInfo(item.agent).abbreviation", html)
            self.assertIn("percentageValue", html)
            self.assertIn("directionArrow", html)
            self.assertIn("Higher is better", html)
            self.assertIn("metric.series", html)
            self.assertNotIn("metric-select", html)

    def test_signal_coverage_summary_uses_paper_tc_and_sf_formulas(self) -> None:
        aggregate = _aggregate_signal_coverage(
            ["TS", "TS", "TO", "SO", "BF", "unavailable"]
        )

        self.assertEqual(
            aggregate["counts"],
            {"TS": 2, "TO": 1, "SO": 1, "BF": 1, "unavailable": 1},
        )
        self.assertEqual(aggregate["classified"], 5)
        self.assertEqual(aggregate["total"], 6)
        self.assertEqual(aggregate["coverage"], 0.8333)
        self.assertEqual(aggregate["tc"], 0.6)
        self.assertEqual(aggregate["sf"], 0.4)

    def test_diagnostic_classification(self) -> None:
        self.assertEqual(classify_diagnostic("a postcondition could not be proved", "error"), "postcondition")
        self.assertEqual(classify_diagnostic("failure to decrease termination measure", "error"), "termination")
        self.assertEqual(classify_diagnostic("unresolved identifier", "error"), "resolution")

    @unittest.skipUnless(shutil.which("dafny"), "dafny not installed")
    def test_dafny_smoke_analysis(self) -> None:
        analysis = analyze_dafny(REFERENCE, role="prediction")

        self.assertTrue(analysis.format_ok)
        self.assertTrue(analysis.compile_ok)
        self.assertTrue(analysis.verify_ok)
        self.assertIsNotNone(analysis.formatted_text)


if __name__ == "__main__":
    unittest.main()
