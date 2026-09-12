from __future__ import annotations

import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from vcg_benchmark.agents import AgentOutput
from vcg_benchmark.metrics.lean.batch import (
    BatchMetricItem,
    PersistentGTEDService,
    assemble_lean_metrics,
    evaluate_beq_batch,
    evaluate_fast_batch,
    evaluate_gted_batch,
)
from vcg_benchmark.batch_runner import (
    _generation_identity,
    _load_jsonl,
    _warn_unavailable_metrics,
    run_batched_lean_specgen,
)
from vcg_benchmark.metrics.lean.adapters.gted import GTEDResult
from vcg_benchmark.metrics.lean.adapters.leaninteract import BEqPlusResult
from vcg_benchmark.reports import AuthenticationError
from vcg_benchmark.tasks import AgentTask, EvalTask


def lean_task(index: int) -> EvalTask:
    return EvalTask.from_fields(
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

    def run(self, _task: AgentTask) -> AgentOutput:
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


def run_args(tmp: str, tasks: list[EvalTask], agent: FakeAgent) -> dict[str, object]:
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
        "disable_beq": False,
        "disable_gted": False,
        "disable_leanscorer": True,
        "abort_on_auth_error": True,
        "typecheck_workers": 2,
        "beq_workers": 1,
        "gted_workers": 1,
        "gted_batch_size": 4,
        "show_progress": False,
    }


class BatchRunnerTests(unittest.TestCase):
    def test_unavailable_metric_warning_groups_reason_and_uses_tqdm_write(self) -> None:
        unavailable = {
            "value": None,
            "detail": {"available": False, "reason": "timeout_after_30_sec", "raw": {}},
        }
        fast = {
            "value": {"verina_pass_at_1": None, "positive_test_recall": None},
            "detail": {
                "verina_pass_at_1": unavailable["detail"],
                "positive_test_recall": unavailable["detail"],
            },
        }
        disabled = {
            "value": None,
            "detail": {"available": False, "reason": "disabled_by_configuration", "raw": {}},
        }
        with patch("vcg_benchmark.batch_runner.tqdm.write") as written:
            _warn_unavailable_metrics(
                "row-17",
                typecheck={"value": True, "detail": None},
                fast=fast,
                beq=unavailable,
                gted={"value": 0.5, "detail": {"available": True}},
                leanscorer=disabled,
            )
        written.assert_called_once()
        message = written.call_args.args[0]
        self.assertIn("row_id=row-17", message)
        self.assertIn("beq", message)
        self.assertIn("positive_test_recall", message)
        self.assertIn("verina_pass_at_1", message)
        self.assertIn("timeout_after_30_sec", message)
        self.assertNotIn("leanscorer", message)

    def test_disabled_beq_and_gted_do_not_start_adapters(self) -> None:
        task = lean_task(1)
        agent = FakeAgent([AgentOutput("def p : Prop := True")])
        with tempfile.TemporaryDirectory() as tmp, patch(
                "vcg_benchmark.batch_runner.evaluate_typecheck_batch",
                side_effect=lambda items, **_: metric_records(items, True, detail=False),
            ), patch(
                "vcg_benchmark.batch_runner.evaluate_beq_batch"
            ) as evaluate_beq, patch(
                "vcg_benchmark.batch_runner.evaluate_gted_batch"
            ) as evaluate_gted:
            args = run_args(tmp, [task], agent)
            args["disable_beq"] = True
            args["disable_gted"] = True
            report = run_batched_lean_specgen(**args)
        evaluate_beq.assert_not_called()
        evaluate_gted.assert_not_called()
        metrics = report.results[0].metrics
        self.assertIsNone(metrics["beq"])
        self.assertIsNone(metrics["gted"])
        self.assertEqual(
            metrics["metric_details"]["beq"]["reason"],
            "disabled_by_configuration",
        )
        self.assertEqual(
            metrics["metric_details"]["gted"]["reason"],
            "disabled_by_configuration",
        )

    def test_common_profile_error_schema_has_only_common_metrics(self) -> None:
        item = BatchMetricItem(lean_task(1), AgentOutput("", error="agent failed"))
        fast = evaluate_fast_batch(
            [item],
            workers=1,
            timeout_sec=1,
            lean_workspace=None,
            include_verina=False,
        )[item.task.task_id]
        metrics = assemble_lean_metrics(
            item,
            {"value": None, "detail": None},
            {"value": None, "detail": {"available": False, "reason": "agent_error", "raw": {}}},
            {"value": None, "detail": {"available": False, "reason": "agent_error", "raw": {}}},
            {"value": None, "detail": {"available": False, "reason": "excluded", "raw": {}}},
            fast=fast,
            common_metrics_only=True,
        )
        self.assertEqual(
            set(metrics) - {"metric_details"},
            {
                "typecheck_ok",
                "normalized_exact_match",
                "signature_f1",
                "logical_atom_f1",
                "beq",
                "gted",
                "signal_coverage_cell",
            },
        )
    def test_generation_pool_is_bounded_and_resume_skips_calls(self) -> None:
        barrier = threading.Barrier(3)
        lock = threading.Lock()
        state = {"active": 0, "peak": 0, "calls": 0}

        class ConcurrentAgent(FakeAgent):
            def run(self, task):
                with lock:
                    state["active"] += 1
                    state["calls"] += 1
                    state["peak"] = max(state["peak"], state["active"])
                barrier.wait(timeout=5)
                with lock:
                    state["active"] -= 1
                return AgentOutput("def p : Prop := True")

        with tempfile.TemporaryDirectory() as tmp:
            args = run_args(tmp, [lean_task(i) for i in range(9)], ConcurrentAgent([]))
            args.update(generation_only=True, generation_workers=3)
            run_batched_lean_specgen(**args)
            run_batched_lean_specgen(**args)
            self.assertEqual(state["peak"], 3)
            self.assertEqual(state["calls"], 9)
            self.assertEqual(len(_load_jsonl(Path(tmp) / "generations.jsonl")), 9)
            self.assertEqual(len(_load_jsonl(Path(tmp) / "generation-attempts.jsonl")), 9)

    def test_invalid_worker_count_rejected_before_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            agent = FakeAgent([])
            args = run_args(tmp, [lean_task(1)], agent)
            args["generation_workers"] = 0
            with self.assertRaisesRegex(ValueError, "generation_workers must be positive"):
                run_batched_lean_specgen(**args)
            self.assertEqual(agent.calls, 0)

    def test_metric_selection_skips_unselected_workers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch(
            "vcg_benchmark.batch_runner.evaluate_typecheck_batch"
        ) as typecheck, patch(
            "vcg_benchmark.batch_runner.evaluate_fast_batch"
        ) as fast, patch(
            "vcg_benchmark.batch_runner.evaluate_gted_batch"
        ) as gted, patch(
            "vcg_benchmark.batch_runner.evaluate_beq_batch",
            side_effect=lambda items, **_: metric_records(items, 1.0),
        ) as beq:
            args = run_args(tmp, [lean_task(1)], FakeAgent([AgentOutput("p")]))
            args["metric_groups"] = {"beq"}
            report = run_batched_lean_specgen(**args)
            typecheck.assert_not_called()
            fast.assert_not_called()
            gted.assert_not_called()
            beq.assert_called_once()
            self.assertEqual(report.results[0].metrics["beq"], 1.0)

    def test_jsonl_loader_tolerates_incomplete_final_line(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.jsonl"
            path.write_text('{"task_id":"ok","value":1}\n{"task_id":', encoding="utf-8")
            self.assertEqual(set(_load_jsonl(path)), {"ok"})

    def test_generation_identity_changes_with_model_not_metric_workers(self) -> None:
        agent = FakeAgent([])
        with patch.dict(
            "os.environ",
            {"VCG_LLM_PROVIDER": "openai", "OPENAI_MODEL": "model-a"},
            clear=False,
        ):
            first = _generation_identity(agent)
        with patch.dict(
            "os.environ",
            {"VCG_LLM_PROVIDER": "openai", "OPENAI_MODEL": "model-b"},
            clear=False,
        ):
            second = _generation_identity(agent)
        self.assertNotEqual(first, second)

    def test_transient_generation_retries_then_persists_success(self) -> None:
        task = lean_task(1)
        agent = FakeAgent(
            [AgentOutput("", error="Vertex HTTP 503"), AgentOutput("def p : Prop := True")]
        )
        with tempfile.TemporaryDirectory() as tmp, patch(
            "vcg_benchmark.batch_runner._retry_delays", return_value=[0.0]
        ), patch("vcg_benchmark.batch_runner.time.sleep"):
            args = run_args(tmp, [task], agent)
            args["generation_only"] = True
            run_batched_lean_specgen(**args)
            rows = _load_jsonl(Path(tmp) / "generations.jsonl")
            self.assertEqual(rows[task.task_id]["status"], "success")
            self.assertEqual(agent.calls, 2)

    def test_permanent_failure_is_not_cached_and_is_retried_next_run(self) -> None:
        task = lean_task(1)
        with tempfile.TemporaryDirectory() as tmp:
            failed = FakeAgent([AgentOutput("", error="invalid response")])
            args = run_args(tmp, [task], failed)
            args["generation_only"] = True
            args["allow_permanent_generation_failures"] = True
            run_batched_lean_specgen(**args)
            self.assertFalse((Path(tmp) / "generations.jsonl").exists())

            recovered = FakeAgent([AgentOutput("def p : Prop := True")])
            retry_args = run_args(tmp, [task], recovered)
            retry_args["generation_only"] = True
            run_batched_lean_specgen(**retry_args)
            self.assertEqual(recovered.calls, 1)
            self.assertEqual(
                _load_jsonl(Path(tmp) / "generations.jsonl")[task.task_id]["status"],
                "success",
            )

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
            self.assertEqual(leanscorer.call_count, 0)

    def test_refresh_discards_generation_and_metric_checkpoints(self) -> None:
        tasks = [lean_task(1)]
        with tempfile.TemporaryDirectory() as tmp, (
            patch(
                "vcg_benchmark.batch_runner.evaluate_typecheck_batch",
                side_effect=lambda items, **_: metric_records(items, True, detail=False),
            )
        ), patch(
            "vcg_benchmark.batch_runner.evaluate_beq_batch",
            side_effect=lambda items, **_: metric_records(items, 0.0),
        ), patch(
            "vcg_benchmark.batch_runner.evaluate_gted_batch",
            side_effect=lambda items, **_: metric_records(items, 0.75),
        ):
            first = FakeAgent([AgentOutput("p1")])
            run_batched_lean_specgen(**run_args(tmp, tasks, first))
            refreshed = FakeAgent([AgentOutput("p2")])
            args = run_args(tmp, tasks, refreshed)
            args["refresh_generation_cache"] = True
            run_batched_lean_specgen(**args)
            self.assertEqual(first.calls, 1)
            self.assertEqual(refreshed.calls, 1)
            self.assertEqual(_load_jsonl(Path(tmp) / "generations.jsonl")["lean-1"]["output"], "p2")

    def test_changed_generation_identity_supersedes_manifest_without_reusing_cache(self) -> None:
        tasks = [lean_task(1)]
        agent = FakeAgent([AgentOutput("p1")])
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "generation-manifest.json"
            manifest.write_text('{"schema_version": 999}\n', encoding="utf-8")
            args = run_args(tmp, tasks, agent)
            args["generation_only"] = True
            run_batched_lean_specgen(**args)
            self.assertNotEqual(
                json.loads(manifest.read_text(encoding="utf-8")),
                {"schema_version": 999},
            )
            self.assertTrue((Path(tmp) / "generation-manifest-history.jsonl").is_file())
            self.assertEqual(agent.calls, 1)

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
                    Path(tmp) / "generations.jsonl"
                ).read_text(encoding="utf-8").splitlines()
            ]
            self.assertEqual([row["task_id"] for row in rows], ["lean-1"])
            self.assertFalse(any((Path(tmp) / ".checkpoints").glob("*/typecheck-*.jsonl")))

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
            self.assertEqual(
                len(list((Path(tmp) / ".checkpoints").glob("*/typecheck-*.jsonl"))),
                1,
            )
            partial_rows = [
                json.loads(line)
                for line in (Path(tmp) / "results.jsonl").read_text().splitlines()
            ]
            self.assertEqual(len(partial_rows), 1)
            self.assertEqual(partial_rows[0]["agent"]["metric_report_phase"], "fast_verina")
            self.assertIsNone(partial_rows[0]["metrics"]["beq"])
            self.assertEqual(
                partial_rows[0]["metrics"]["metric_details"]["beq"]["reason"],
                "pending_metric_phase",
            )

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
                "vcg_benchmark.metrics.lean.batch.default_leaninteract_repo",
                return_value=Path("/repo"),
            ),
            patch("vcg_benchmark.metrics.lean.batch.PersistentBEqPlusScorer", FakeScorer),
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

    def test_gted_batch_uses_multiple_persistent_workers(self) -> None:
        items = [
            BatchMetricItem(lean_task(index), AgentOutput(f"prediction-{index}"))
            for index in range(4)
        ]

        class FakeService:
            entered = 0

            def __init__(self, **_: object) -> None:
                pass

            def __enter__(self):
                type(self).entered += 1
                return self

            def __exit__(self, *_: object) -> None:
                pass

            def score_with_isolation(self, chunk):
                return [
                    (item, GTEDResult(True, {"similarity": 0.75}, ""))
                    for item in chunk
                ]

        with (
            patch(
                "vcg_benchmark.metrics.lean.batch.default_gted_repo",
                return_value=Path("/repo"),
            ),
            patch(
                "vcg_benchmark.metrics.lean.batch.PersistentGTEDService",
                FakeService,
            ),
        ):
            results = evaluate_gted_batch(
                items,
                batch_size=1,
                workers=2,
                timeout_sec=100,
            )

        self.assertEqual(FakeService.entered, 2)
        self.assertEqual(len(results), 4)
        self.assertTrue(all(record["value"] == 0.75 for record in results.values()))


if __name__ == "__main__":
    unittest.main()
