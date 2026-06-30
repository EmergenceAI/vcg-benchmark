from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vcg_benchmark.agents import AgentOutput, SubprocessAgent
from vcg_benchmark.dafny import (
    analyze_dafny,
    classify_diagnostic,
    extract_declarations,
    hole_annotations,
    normalize_text,
)
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.metrics import compute_metrics
from vcg_benchmark.tasks import SpecGenTask


REFERENCE = """method solve(x: int) returns (y: int)
  requires x >= 0
  ensures y == x + 1
{
  y := x + 1;
}
"""


def task(reference: str = REFERENCE) -> SpecGenTask:
    return SpecGenTask(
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
                "print(json.dumps({'output': task['output'], 'metadata': {'model': 'oracle'}}))\n",
                encoding="utf-8",
            )
            output = SubprocessAgent([sys.executable, str(script)]).run(task())

        self.assertEqual(output.output, REFERENCE)
        self.assertEqual(output.metadata["model"], "oracle")
        self.assertFalse(output.error)

    def test_subprocess_agent_accepts_raw_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "agent.py"
            script.write_text("print('method solve() {}')\n", encoding="utf-8")
            output = SubprocessAgent([sys.executable, str(script)]).run(task())

        self.assertIn("method solve", output.output)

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

    def test_metric_exact_match_without_dafny(self) -> None:
        with patch("vcg_benchmark.dafny.shutil.which", return_value=None):
            metrics = compute_metrics(task(), AgentOutput(REFERENCE))

        self.assertTrue(metrics["raw_exact_match"])
        self.assertTrue(metrics["normalized_exact_match"])
        self.assertIsNone(metrics["prediction_compile_ok"])
        self.assertEqual(metrics["requires_f1"], 1.0)
        self.assertEqual(metrics["ensures_f1"], 1.0)

    def test_metric_missing_postcondition(self) -> None:
        prediction = """method solve(x: int) returns (y: int)
  requires x >= 0
{
  y := x + 1;
}
"""
        with patch("vcg_benchmark.dafny.shutil.which", return_value=None):
            metrics = compute_metrics(task(), AgentOutput(prediction))

        self.assertEqual(metrics["requires_f1"], 1.0)
        self.assertEqual(metrics["ensures_recall"], 0.0)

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
