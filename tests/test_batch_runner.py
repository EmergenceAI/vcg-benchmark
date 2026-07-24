from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from vcg_benchmark.agents import AgentOutput
from vcg_benchmark.batch_metrics import (
    BatchMetricItem,
    PersistentGTEDService,
    assemble_lean_metrics,
    evaluate_beq_batch,
)
from vcg_benchmark.batch_runner import (
    IncompatibleCheckpointError,
    run_batched_lean_specgen,
)
from vcg_benchmark.gted_adapter import GTEDResult
from vcg_benchmark.leaninteract_adapter import BEqPlusResult
from vcg_benchmark.reports import AuthenticationError
from vcg_benchmark.tasks import SpecGenTask


def lean_task(index: int) -> SpecGenTask:
    return SpecGenTask(
        task_id=f"lean-{index}",
        input=f"Return {index}.",
        reference=f"def problem_spec (impl : Nat) : Prop := impl = {index}",
        language="lean4",
        stage="specgen",
        backend="lean",
        source_dataset="test",
        source_split="train",
        source_id=str(index),
        task_family_id=f"family-{index}",
        license="mit",
        metadata={},
    )


class FakeAgent:
    name = "fake"
    version = "v1"
    command = ("fake-agent",)
    timeout_sec = 10.0

    def __init__(self, outputs: list[AgentOutput]) -> None:
        self.outputs = list(outputs)
        self.calls = 0

    def run(self, _task: SpecGenTask) -> AgentOutput:
        self.calls += 1
        return self.outputs.pop(0)


def metric_records(items: list[BatchMetricItem], value: object, *, detail: bool = True):
    return {
        item.task.task_id: {
            "value": value,
            "detail": (
                {"available": True, "reason": "", "raw": {"score": value}}
                if detail
                else None
            ),
        }
        for item in items
    }


def run_args(tmp: str, tasks: list[SpecGenTask], agent: FakeAgent) -> dict[str, object]:
    return {
        "tasks": tasks,
        "agent": agent,
        "out_dir": Path(tmp),
        "dataset_root": None,
        "random_seed": 1,
        "max_cases": None,
        "sample_cases": len(tasks),
        "source_datasets": None,
        "timeout_sec": 1.0,
        "lean_workspace": None,
        "disable_leanscorer": True,
        "abort_on_auth_error": True,
        "typecheck_workers": 2,
        "beq_workers": 1,
        "gted_batch_size": 4,
        "show_progress": False,
    }


class BatchRunnerTests(unittest.TestCase):
    def test_checkpoint_resume_skips_completed_generation_and_metrics(self) -> None:
        tasks = [lean_task(1), lean_task(2)]
        agent = FakeAgent([AgentOutput("p1"), AgentOutput("p2")])
        with tempfile.TemporaryDirectory() as tmp:
            with (
                patch(
                    "vcg_benchmark.batch_runner.evaluate_typecheck_batch",
                    side_effect=lambda items, **_: metric_records(items, True, detail=False),
                ) as typecheck,
                patch(
                    "vcg_benchmark.batch_runner.evaluate_beq_batch",
                    side_effect=lambda items, **_: metric_records(items, 0.0),
                ) as beq,
                patch(
                    "vcg_benchmark.batch_runner.evaluate_gted_batch",
                    side_effect=lambda items, **_: metric_records(items, 0.75),
                ) as gted,
                patch(
                    "vcg_benchmark.batch_runner.evaluate_leanscorer_batch",
                    side_effect=lambda items, **_: {
                        item.task.task_id: {
                            "value": None,
                            "detail": {
                                "available": False,
                                "reason": "disabled_by_configuration",
                                "raw": {},
                            },
                        }
                        for item in items
                    },
                ) as leanscorer,
            ):
                first = run_batched_lean_specgen(**run_args(tmp, tasks, agent))
                second = run_batched_lean_specgen(**run_args(tmp, tasks, agent))

            self.assertEqual(agent.calls, 2)
            self.assertEqual(len(first.results), 2)
            self.assertEqual([row.task_id for row in second.results], ["lean-1", "lean-2"])
            self.assertEqual(typecheck.call_count, 1)
            self.assertEqual(beq.call_count, 1)
            self.assertEqual(gted.call_count, 1)
            self.assertEqual(leanscorer.call_count, 1)

    def test_incompatible_manifest_fails_without_overwriting(self) -> None:
        tasks = [lean_task(1)]
        agent = FakeAgent([AgentOutput("p1")])
        with tempfile.TemporaryDirectory() as tmp:
            checkpoint = Path(tmp) / ".checkpoints"
            checkpoint.mkdir()
            manifest = checkpoint / "manifest.json"
            manifest.write_text('{"schema_version": 999}\n', encoding="utf-8")
            original = manifest.read_text(encoding="utf-8")
            with self.assertRaises(IncompatibleCheckpointError):
                run_batched_lean_specgen(**run_args(tmp, tasks, agent))
            self.assertEqual(manifest.read_text(encoding="utf-8"), original)
            self.assertEqual(agent.calls, 0)

    def test_authentication_abort_preserves_prior_generation_checkpoint(self) -> None:
        tasks = [lean_task(1), lean_task(2)]
        agent = FakeAgent(
            [
                AgentOutput("p1"),
                AgentOutput("", error="gcloud.auth.print-access-token: reauthentication failed"),
            ]
        )
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(AuthenticationError):
                run_batched_lean_specgen(**run_args(tmp, tasks, agent))
            rows = [
                json.loads(line)
                for line in (
                    Path(tmp) / ".checkpoints" / "generation.jsonl"
                ).read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual([row["task_id"] for row in rows], ["lean-1"])
            self.assertFalse((Path(tmp) / ".checkpoints" / "typecheck.jsonl").exists())

    def test_resume_after_metric_phase_does_not_repeat_completed_phase(self) -> None:
        tasks = [lean_task(1)]
        agent = FakeAgent([AgentOutput("p1")])
        with tempfile.TemporaryDirectory() as tmp:
            with (
                patch(
                    "vcg_benchmark.batch_runner.evaluate_typecheck_batch",
                    side_effect=lambda items, **_: metric_records(items, True, detail=False),
                ) as typecheck,
                patch(
                    "vcg_benchmark.batch_runner.evaluate_beq_batch",
                    side_effect=RuntimeError("interrupted"),
                ),
            ):
                with self.assertRaisesRegex(RuntimeError, "interrupted"):
                    run_batched_lean_specgen(**run_args(tmp, tasks, agent))
            self.assertTrue((Path(tmp) / ".checkpoints" / "typecheck.jsonl").is_file())

            with (
                patch(
                    "vcg_benchmark.batch_runner.evaluate_typecheck_batch"
                ) as resumed_typecheck,
                patch(
                    "vcg_benchmark.batch_runner.evaluate_beq_batch",
                    side_effect=lambda items, **_: metric_records(items, 0.0),
                ),
                patch(
                    "vcg_benchmark.batch_runner.evaluate_gted_batch",
                    side_effect=lambda items, **_: metric_records(items, 0.5),
                ),
                patch(
                    "vcg_benchmark.batch_runner.evaluate_leanscorer_batch",
                    side_effect=lambda items, **_: {
                        item.task.task_id: {
                            "value": None,
                            "detail": {
                                "available": False,
                                "reason": "disabled_by_configuration",
                                "raw": {},
                            },
                        }
                        for item in items
                    },
                ),
            ):
                report = run_batched_lean_specgen(**run_args(tmp, tasks, agent))
            resumed_typecheck.assert_not_called()
            self.assertEqual(report.results[0].metrics["signal_coverage_cell"], "TS")

    def test_beq_reuses_one_persistent_scorer(self) -> None:
        items = [
            BatchMetricItem(lean_task(index), AgentOutput(f"prediction {index}"))
            for index in range(3)
        ]
        state = {"enter": 0, "score": 0, "exit": 0}

        class FakeScorer:
            def __init__(self, **_kwargs: object) -> None:
                pass

            def __enter__(self):
                state["enter"] += 1
                return self

            def __exit__(self, *_exc: object) -> None:
                state["exit"] += 1

            def score(self, _reference: str, _prediction: str) -> BEqPlusResult:
                state["score"] += 1
                return BEqPlusResult(True, {"score": 0.0}, "")

        with (
            patch(
                "vcg_benchmark.batch_metrics.default_leaninteract_repo",
                return_value=Path("/repo"),
            ),
            patch("vcg_benchmark.batch_metrics.PersistentBEqPlusScorer", FakeScorer),
        ):
            results = evaluate_beq_batch(
                items,
                workers=1,
                timeout_sec=10,
                lean_workspace=None,
            )
        self.assertEqual(len(results), 3)
        self.assertEqual(state, {"enter": 1, "score": 3, "exit": 1})

    def test_batch_metric_assembly_matches_expected_legacy_values(self) -> None:
        item = BatchMetricItem(lean_task(1), AgentOutput("prediction"))
        metrics = assemble_lean_metrics(
            item,
            {"value": True, "detail": None},
            {
                "value": 0.0,
                "detail": {"available": True, "reason": "", "raw": {"score": 0.0}},
            },
            {
                "value": 0.75,
                "detail": {"available": True, "reason": "", "raw": {"similarity": 0.75}},
            },
            {
                "value": None,
                "detail": {
                    "available": False,
                    "reason": "disabled_by_configuration",
                    "raw": {},
                },
            },
        )
        self.assertEqual(metrics["typecheck_ok"], True)
        self.assertEqual(metrics["beq"], 0.0)
        self.assertEqual(metrics["gted"], 0.75)
        self.assertIsNone(metrics["leanscorer"])
        self.assertEqual(metrics["signal_coverage_cell"], "TS")

    def test_gted_timeout_recursively_isolates_failed_row(self) -> None:
        items = [
            BatchMetricItem(lean_task(index), AgentOutput(f"prediction {index}"))
            for index in range(3)
        ]

        class FakeService(PersistentGTEDService):
            def __init__(self) -> None:
                super().__init__(timeout_sec=5, batch_size=3)

            def _request(self, request_items):
                if len(request_items) > 1:
                    return None
                if request_items[0].task.task_id == "lean-1":
                    return None
                return [GTEDResult(True, {"similarity": 1.0}, "")]

        isolated = FakeService().score_with_isolation(items)
        by_id = {item.task.task_id: result for item, result in isolated}
        self.assertTrue(by_id["lean-0"].available)
        self.assertEqual(by_id["lean-1"].reason, "timeout_after_5_sec")
        self.assertTrue(by_id["lean-2"].available)


if __name__ == "__main__":
    unittest.main()
