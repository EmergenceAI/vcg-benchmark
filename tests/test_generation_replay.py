import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from test_batch_runner import FakeAgent, lean_task, run_args, metric_records
from vcg_benchmark.agents import AgentOutput
from vcg_benchmark.batch_runner import run_batched_lean_specgen

class ReplayTests(unittest.TestCase):
    def test_replay_preserves_identity_and_source_without_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, dest = Path(tmp)/"source", Path(tmp)/"dest"
            agent = FakeAgent([AgentOutput("def problem_spec : Prop := True")])
            task = lean_task(1)
            run_batched_lean_specgen(**run_args(str(source), [task], agent), generation_only=True)
            before = {p.name:p.read_bytes() for p in source.glob("*") if p.is_file()}
            agent.command = ("/linux/python", "/linux/agent.py")
            with patch("vcg_benchmark.batch_runner.evaluate_typecheck_batch", side_effect=lambda items, **kw: metric_records(items, True)), patch("vcg_benchmark.batch_runner.evaluate_fast_batch", side_effect=lambda items, **kw: metric_records(items, {})):
                kwargs = run_args(str(dest), [task], agent)
                kwargs.update(disable_beq=True, disable_gted=True)
                report = run_batched_lean_specgen(**kwargs, metrics_only=True, generation_source=source)
            self.assertEqual(agent.calls, 1)
            self.assertEqual(before, {p.name:p.read_bytes() for p in source.glob("*") if p.is_file()})
            self.assertEqual(report.results[0].agent["generation_identity"]["command"], ["fake-agent"])
            self.assertEqual(report.results[0].prediction, "def problem_spec : Prop := True")

    def test_rejects_missing_or_changed_saved_generation(self):
        for change in ("missing", "fingerprint"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                source, dest = Path(tmp)/"source", Path(tmp)/"dest"
                agent = FakeAgent([AgentOutput("def p : Prop := True")])
                task = lean_task(1)
                run_batched_lean_specgen(**run_args(str(source), [task], agent), generation_only=True)
                path = source/"generations.jsonl"
                row = json.loads(path.read_text())
                row["task_fingerprint"] = "changed"
                path.write_text("" if change == "missing" else json.dumps(row)+"\n")
                with self.assertRaises(ValueError):
                    run_batched_lean_specgen(**run_args(str(dest), [task], agent), metrics_only=True, generation_source=source)
                self.assertEqual(agent.calls, 1)

class GTEDWorkspaceTests(unittest.TestCase):
    def test_accepts_both_lake_config_formats(self):
        from vcg_benchmark.metrics.lean.adapters.gted import default_gted_lean_workspace
        import os
        for filename in ("lakefile.lean", "lakefile.toml"):
            with tempfile.TemporaryDirectory() as tmp:
                (Path(tmp)/filename).write_text("")
                with patch.dict(os.environ, {"VCG_GTED_LEAN_WORKSPACE":tmp}):
                    self.assertEqual(default_gted_lean_workspace(), Path(tmp))

class ReplayEngineGuardTests(unittest.TestCase):
    def test_nonbatch_replay_is_rejected_without_running_agent(self):
        from vcg_benchmark.reports import run_benchmark
        agent=FakeAgent([])
        with tempfile.TemporaryDirectory() as tmp, patch("vcg_benchmark.reports.load_tasks",return_value=[]):
            with self.assertRaises(ValueError):
                run_benchmark(agent=agent,out_dir=Path(tmp)/"out",backend="dafny",metrics_only=True,generation_source=Path(tmp)/"source")
        self.assertEqual(agent.calls,0)
