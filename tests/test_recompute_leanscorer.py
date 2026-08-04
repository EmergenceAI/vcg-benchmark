from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from vcg_benchmark.metrics.lean.adapters.mathesis import LeanScorerResult


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "recompute_leanscorer.py"
SPEC = importlib.util.spec_from_file_location("recompute_leanscorer", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
recompute = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(recompute)


class RecomputeLeanScorerTests(TestCase):
    def test_refresh_changes_only_leanscorer_fields(self) -> None:
        original = {
            "task_id": "task-1",
            "backend": "lean",
            "language": "lean4",
            "source_dataset": "test",
            "source_split": "test",
            "source_id": "1",
            "task_family_id": "family-1",
            "prediction": "def problem_spec : Prop := True",
            "reference": "def problem_spec : Prop := True",
            "metrics": {
                "typecheck_ok": True,
                "beq": 1.0,
                "gted": 0.75,
                "leanscorer": None,
                "signal_coverage_cell": "TS",
                "metric_details": {
                    "beq": {"available": True},
                    "gted": {"available": True},
                    "leanscorer": {"available": False, "reason": "missing"},
                },
            },
            "agent": {"name": "agent", "version": "v1"},
            "error": "",
            "latency_sec": 1.25,
        }
        with tempfile.TemporaryDirectory() as tmp:
            run_dir = Path(tmp)
            (run_dir / "results.jsonl").write_text(json.dumps(original) + "\n")
            with patch.object(
                recompute,
                "run_mathesis_leanscorer",
                return_value=LeanScorerResult(True, {"score": 0.8, "raw": {"lean_score": 0.8}}),
            ):
                recompute.refresh_run(
                    run_dir,
                    timeout_sec=30,
                    inputs={"task-1": "informal task"},
                )
            refreshed = json.loads((run_dir / "results.jsonl").read_text().strip())

        self.assertEqual(refreshed["prediction"], original["prediction"])
        self.assertEqual(refreshed["error"], original["error"])
        for name in ("typecheck_ok", "beq", "gted", "signal_coverage_cell"):
            self.assertEqual(refreshed["metrics"][name], original["metrics"][name])
        self.assertEqual(refreshed["metrics"]["metric_details"]["beq"], original["metrics"]["metric_details"]["beq"])
        self.assertEqual(refreshed["metrics"]["metric_details"]["gted"], original["metrics"]["metric_details"]["gted"])
        self.assertEqual(refreshed["metrics"]["leanscorer"], 0.8)
        self.assertTrue(refreshed["metrics"]["metric_details"]["leanscorer"]["available"])
