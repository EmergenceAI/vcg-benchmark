"""Checkpoint-friendly batched Lean SpecGen metric evaluation."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import json
import os
from pathlib import Path
import select
from queue import Queue, Empty
from threading import Thread
import subprocess
import sys
from typing import Any, Callable

from ...agents import AgentOutput
from ...lean import analyze_lean
from ...lean_session import with_lean_sessions, bind_session_pool, current_session_pool
from ...tasks import EvalTask
from ...processes import IS_WINDOWS, process_group_options, stop_process_tree
from .adapters.gted import (
    GTEDResult,
    default_gted_repo,
    project_gted_statement,
    run_gted_library,
)
from .adapters.leaninteract import (
    BEqPlusResult,
    PersistentBEqPlusScorer,
    _as_theorem,
    default_leaninteract_repo,
    run_leaninteract_beq_plus,
)
from .adapters.mathesis import run_mathesis_leanscorer
from .fast import compute_fast_metrics
from .projection import (
    MATHLIB_CONTEXT_FINGERPRINT,
    project_specgen_artifact,
    with_mathlib_context,
)
from .specgen import SIGNAL_COVERAGE_GTED_THRESHOLD


@dataclass(frozen=True)
class BatchMetricItem:
    task: EvalTask
    output: AgentOutput


MetricRecord = dict[str, Any]


def _detail(available: bool, reason: str, raw: dict[str, Any]) -> dict[str, Any]:
    return {"available": available, "reason": "" if available else reason, "raw": raw}


def _skip_reason(item: BatchMetricItem) -> str:
    if item.output.error:
        return "agent_error"
    if not item.output.output.strip():
        return "empty_prediction"
    return ""


def _typecheck_record(item: BatchMetricItem, timeout: float, workspace: Path | None) -> MetricRecord:
    reason = _skip_reason(item)
    if reason:
        return {"value": None if reason == "agent_error" else False, "detail": None}
    analysis = analyze_lean(
        with_mathlib_context(item.output.output),
        role="prediction",
        timeout_sec=timeout,
        lean_workspace=workspace,
    )
    return {
        "value": analysis.compile_ok,
        "detail": _detail(
            analysis.compile_ok is not None,
            analysis.skipped_reason if analysis.compile_ok is None else "",
            {
                "evaluation_context": "import Mathlib",
                "context_fingerprint": MATHLIB_CONTEXT_FINGERPRINT,
                "analysis": analysis.to_json(),
            },
        ),
    }


@with_lean_sessions
def evaluate_typecheck_batch(
    items: list[BatchMetricItem],
    *,
    workers: int,
    timeout_sec: float,
    lean_workspace: Path | None,
    completed: Callable[[str, MetricRecord], None] | None = None,
) -> dict[str, MetricRecord]:
    results: dict[str, MetricRecord] = {}
    with ThreadPoolExecutor(max_workers=max(1, workers), initializer=bind_session_pool,
                            initargs=(current_session_pool(),)) as executor:
        futures = {
            executor.submit(_typecheck_record, item, timeout_sec, lean_workspace): item.task.task_id
            for item in items
        }
        for future in as_completed(futures):
            task_id = futures[future]
            results[task_id] = future.result()
            if completed:
                completed(task_id, results[task_id])
    return results


@with_lean_sessions
def evaluate_fast_batch(
    items: list[BatchMetricItem],
    *,
    workers: int,
    timeout_sec: float,
    lean_workspace: Path | None,
    include_verina: bool = True,
    completed: Callable[[str, MetricRecord], None] | None = None,
) -> dict[str, MetricRecord]:
    """Evaluate deterministic and VERINA metrics concurrently and checkpointably."""
    def score(item: BatchMetricItem) -> MetricRecord:
        reason = _skip_reason(item)
        if reason:
            if not include_verina:
                return {
                    "value": {
                        "normalized_exact_match": False,
                        "signature_f1": 0.0,
                        "logical_atom_f1": 0.0,
                    },
                    "detail": {
                        "_operational": {"evaluation_time_sec": 0.0}
                    },
                }
            unavailable = {
                name: _detail(False, reason, {})
                for name in (
                    "required_input_recall",
                    "positive_test_recall", "negative_test_rejection",
                    "behavioral_balanced_accuracy", "soundness_status",
                    "completeness_status", "verina_pass_at_1",
                )
            }
            return {
                "value": {
                    "normalized_exact_match": False,
                    "signature_f1": 0.0,
                    "logical_atom_f1": 0.0,
                    "positive_test_recall": None,
                    "required_input_recall": None,
                    "negative_test_rejection": None,
                    "behavioral_balanced_accuracy": None,
                    "soundness_status": "unavailable",
                    "completeness_status": "unavailable",
                    "verina_pass_at_1": None,
                    "evaluation_time_sec": 0.0,
                },
                "detail": unavailable,
            }
        metrics = compute_fast_metrics(
            item.task,
            item.output.output,
            lean_workspace=lean_workspace,
            timeout_sec=timeout_sec,
            include_verina=include_verina,
        )
        details = metrics.pop("metric_details")
        if not include_verina:
            details["_operational"] = {
                "evaluation_time_sec": metrics.pop("evaluation_time_sec", 0.0)
            }
        return {"value": metrics, "detail": details}

    results: dict[str, MetricRecord] = {}
    with ThreadPoolExecutor(max_workers=max(1, workers), initializer=bind_session_pool,
                            initargs=(current_session_pool(),)) as executor:
        futures = {executor.submit(score, item): item.task.task_id for item in items}
        for future in as_completed(futures):
            task_id = futures[future]
            results[task_id] = future.result()
            if completed:
                completed(task_id, results[task_id])
    return results


def _beq_record(result: BEqPlusResult) -> MetricRecord:
    score = result.metrics.get("score") if result.available else None
    available = result.available and isinstance(score, (int, float, bool))
    reason = result.reason if not available else ""
    if result.available and not available:
        reason = "missing_numeric_score"
    return {
        "value": score if available else None,
        "detail": _detail(available, reason, result.metrics),
    }


def evaluate_beq_batch(
    items: list[BatchMetricItem],
    *,
    workers: int,
    timeout_sec: float,
    lean_workspace: Path | None,
    use_persistent: bool = True,
    completed: Callable[[str, MetricRecord], None] | None = None,
) -> dict[str, MetricRecord]:
    results: dict[str, MetricRecord] = {}
    pending: list[BatchMetricItem] = []
    projections: dict[str, dict[str, Any]] = {}
    for item in items:
        reason = _skip_reason(item)
        if reason:
            results[item.task.task_id] = {
                "value": None,
                "detail": _detail(False, reason, {}),
            }
        else:
            reference = project_specgen_artifact(item.task, item.task.reference, role="reference")
            prediction = project_specgen_artifact(item.task, item.output.output, role="prediction")
            if not reference.available or not prediction.available:
                projection = reference if not reference.available else prediction
                results[item.task.task_id] = {
                    "value": None,
                    "detail": _detail(False, projection.reason, {}),
                }
            else:
                try:
                    _as_theorem(reference.source, "reference_spec")
                except ValueError as exc:
                    results[item.task.task_id] = {
                        "value": None,
                        "detail": _detail(
                            False,
                            f"invalid_reference:{exc}",
                            {"reference_source": reference.source},
                        ),
                    }
                    continue
                projections[item.task.task_id] = {
                    "reference_strategy": reference.strategy,
                    "prediction_strategy": prediction.strategy,
                    "reference_source": reference.source,
                    "prediction_source": prediction.source,
                    "evaluation_context": "import Mathlib",
                    "context_fingerprint": MATHLIB_CONTEXT_FINGERPRINT,
                }
                pending.append(
                    BatchMetricItem(
                        task=EvalTask(**{**item.task.__dict__, "reference": reference.source}),
                        output=AgentOutput(
                            output=prediction.source,
                            raw_output=item.output.raw_output,
                            metadata={
                                **item.output.metadata,
                                "reference_projection": reference.strategy,
                                "prediction_projection": prediction.strategy,
                            },
                            error=item.output.error,
                            latency_sec=item.output.latency_sec,
                        ),
                    )
                )
    for task_id, record in results.items():
        if completed:
            completed(task_id, record)
    if not pending:
        return results
    if not use_persistent:
        for item in pending:
            results[item.task.task_id] = _beq_record(
                run_leaninteract_beq_plus(
                    item.task.reference,
                    item.output.output,
                    timeout_sec=timeout_sec,
                    lean_workspace=lean_workspace,
                )
            )
            results[item.task.task_id]["detail"]["raw"]["projection"] = projections[item.task.task_id]
            if completed:
                completed(item.task.task_id, results[item.task.task_id])
        return results
    if default_leaninteract_repo() is None:
        for item in pending:
            results[item.task.task_id] = {
                "value": None,
                "detail": _detail(False, "missing_leaninteract_repository", {}),
            }
            if completed:
                completed(item.task.task_id, results[item.task.task_id])
        return results

    partitions = [pending[index::max(1, workers)] for index in range(max(1, workers))]

    def score_partition(partition: list[BatchMetricItem]) -> dict[str, MetricRecord]:
        partition_results: dict[str, MetricRecord] = {}
        if not partition:
            return partition_results
        scorer: PersistentBEqPlusScorer | None = None
        try:
            scorer = PersistentBEqPlusScorer(
                timeout_sec=timeout_sec, lean_workspace=lean_workspace
            )
            scorer.__enter__()
            for candidate in partition:
                scored = scorer.score(candidate.task.reference, candidate.output.output)
                partition_results[candidate.task.task_id] = _beq_record(scored)
                partition_results[candidate.task.task_id]["detail"]["raw"]["projection"] = projections[
                    candidate.task.task_id
                ]
                if completed:
                    completed(
                        candidate.task.task_id,
                        partition_results[candidate.task.task_id],
                    )
                unhealthy = not scored.available and any(
                    marker in scored.reason
                    for marker in ("MemoryError", "ConnectionAbortedError", "BrokenPipeError")
                )
                if unhealthy:
                    scorer.__exit__(None, None, None)
                    scorer = PersistentBEqPlusScorer(
                        timeout_sec=timeout_sec, lean_workspace=lean_workspace
                    )
                    scorer.__enter__()
        except Exception as exc:
            reason = f"beq_plus_library_error:{type(exc).__name__}:{exc}"
            for candidate in partition:
                partition_results.setdefault(
                    candidate.task.task_id,
                    {"value": None, "detail": _detail(False, reason, {})},
                )
                partition_results[candidate.task.task_id]["detail"]["raw"].setdefault(
                    "projection", projections[candidate.task.task_id]
                )
                if completed:
                    completed(candidate.task.task_id, partition_results[candidate.task.task_id])
        finally:
            if scorer is not None:
                scorer.__exit__(None, None, None)
        return partition_results

    with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
        for partition_result in executor.map(score_partition, partitions):
            results.update(partition_result)
    return results


class PersistentGTEDService:
    """Supervise a persistent GTED worker and isolate timed-out batches."""

    def __init__(self, *, timeout_sec: float, batch_size: int) -> None:
        self.timeout_sec = timeout_sec
        self.batch_size = max(1, batch_size)
        self._proc: subprocess.Popen[str] | None = None
        self._lines: Queue[str] = Queue()

    def __enter__(self) -> "PersistentGTEDService":
        self._start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._stop()

    def _start(self) -> None:
        if self._proc is not None:
            return
        self._proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "vcg_benchmark.metrics.lean.adapters.gted_batch_worker",
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            **process_group_options(),
            bufsize=1,
        )
        if IS_WINDOWS:
            # Windows select() accepts sockets, not subprocess pipes. Capture
            # this worker's queue so a late old response cannot reach a restart.
            self._lines = Queue()
            stream, lines = self._proc.stdout, self._lines

            def read_lines() -> None:
                try:
                    for line in stream:
                        lines.put(line)
                except (OSError, ValueError):
                    pass
                finally:
                    lines.put("")

            Thread(target=read_lines, daemon=True).start()

    def _stop(self) -> None:
        proc, self._proc = self._proc, None
        if proc is None:
            return
        if proc.poll() is None:
            stop_process_tree(proc, graceful=True)
        if proc.stdin is not None:
            proc.stdin.close()
        if proc.stdout is not None:
            proc.stdout.close()

    def _restart(self) -> None:
        self._stop()
        self._start()

    def _request(self, items: list[BatchMetricItem]) -> list[GTEDResult] | None:
        self._start()
        assert self._proc and self._proc.stdin and self._proc.stdout
        payload = {
            "items": [
                {"reference": item.task.reference, "prediction": item.output.output}
                for item in items
            ]
        }
        try:
            self._proc.stdin.write(json.dumps(payload) + "\n")
            self._proc.stdin.flush()
        except (BrokenPipeError, OSError):
            self._restart()
            return None
        if IS_WINDOWS:
            try:
                line = self._lines.get(timeout=self.timeout_sec)
            except Empty:
                self._restart()
                return None
        else:
            ready, _, _ = select.select([self._proc.stdout], [], [], self.timeout_sec)
            if not ready:
                self._restart()
                return None
            line = self._proc.stdout.readline()
        if not line:
            self._restart()
            return None
        try:
            response = json.loads(line)
            if response.get("error"):
                return [
                    GTEDResult(False, {}, f"gted_worker_error:{response['error']}")
                    for _ in items
                ]
            raw_results = response["results"]
            return [
                GTEDResult(
                    bool(result.get("available")),
                    result.get("metrics") if isinstance(result.get("metrics"), dict) else {},
                    str(result.get("reason", "")),
                )
                for result in raw_results
            ]
        except (KeyError, json.JSONDecodeError, TypeError):
            self._restart()
            return None

    def score_with_isolation(
        self, items: list[BatchMetricItem]
    ) -> list[tuple[BatchMetricItem, GTEDResult]]:
        if not items:
            return []
        response = self._request(items)
        if response is not None and len(response) == len(items):
            retryable_batch_failure = len(items) > 1 and all(
                not result.available
                and (
                    result.reason.startswith("gted_library_error:")
                    or result.reason.startswith("gted_no_hover_data:")
                )
                for result in response
            )
            if not retryable_batch_failure:
                return list(zip(items, response))
        if len(items) == 1:
            return [
                (
                    items[0],
                    GTEDResult(False, {}, f"timeout_after_{self.timeout_sec:g}_sec"),
                )
            ]
        midpoint = len(items) // 2
        return self.score_with_isolation(items[:midpoint]) + self.score_with_isolation(
            items[midpoint:]
        )


def _gted_record(result: GTEDResult) -> MetricRecord:
    score: Any = None
    for name in ("gted", "gted_similarity", "similarity", "score"):
        if name in result.metrics:
            score = result.metrics[name]
            break
    available = result.available and isinstance(score, (int, float, bool))
    reason = result.reason if not available else ""
    if result.available and not available:
        reason = "missing_numeric_score"
    return {
        "value": score if available else None,
        "detail": _detail(available, reason, result.metrics),
    }


def evaluate_gted_batch(
    items: list[BatchMetricItem],
    *,
    batch_size: int,
    workers: int = 1,
    timeout_sec: float,
    use_persistent: bool = True,
    progress: Callable[[int], None] | None = None,
    completed: Callable[[str, MetricRecord], None] | None = None,
) -> dict[str, MetricRecord]:
    results: dict[str, MetricRecord] = {}
    pending: list[BatchMetricItem] = []
    projections: dict[str, dict[str, Any]] = {}
    for item in items:
        reason = _skip_reason(item)
        if reason:
            results[item.task.task_id] = {
                "value": None,
                "detail": _detail(False, reason, {}),
            }
        else:
            reference = project_specgen_artifact(item.task, item.task.reference, role="reference")
            prediction = project_specgen_artifact(item.task, item.output.output, role="prediction")
            if not reference.available or not prediction.available:
                projection = reference if not reference.available else prediction
                results[item.task.task_id] = {
                    "value": None,
                    "detail": _detail(False, projection.reason, {}),
                }
            else:
                reference_statement = project_gted_statement(
                    reference.source, theorem_name="gted_reference"
                )
                if not reference_statement.available:
                    results[item.task.task_id] = {
                        "value": None,
                        "detail": _detail(
                            False,
                            f"invalid_reference:{reference_statement.reason}",
                            {"reference_source": reference.source},
                        ),
                    }
                    continue
                projections[item.task.task_id] = {
                    "reference_strategy": reference.strategy,
                    "prediction_strategy": prediction.strategy,
                    "reference_source": reference.source,
                    "prediction_source": prediction.source,
                    "evaluation_context": "import Mathlib",
                    "context_fingerprint": MATHLIB_CONTEXT_FINGERPRINT,
                }
                pending.append(
                    BatchMetricItem(
                        task=EvalTask(**{**item.task.__dict__, "reference": reference.source}),
                        output=AgentOutput(
                            output=prediction.source,
                            raw_output=item.output.raw_output,
                            metadata=item.output.metadata,
                            error=item.output.error,
                            latency_sec=item.output.latency_sec,
                        ),
                    )
                )
    for task_id, record in results.items():
        if completed:
            completed(task_id, record)
    if not pending:
        return results
    if not use_persistent:
        for item in pending:
            results[item.task.task_id] = _gted_record(
                run_gted_library(
                    item.task.reference, item.output.output, timeout_sec=timeout_sec
                )
            )
            results[item.task.task_id]["detail"]["raw"]["projection"] = projections[item.task.task_id]
            if completed:
                completed(item.task.task_id, results[item.task.task_id])
            if progress:
                progress(1)
        return results
    if default_gted_repo() is None:
        for item in pending:
            results[item.task.task_id] = {
                "value": None,
                "detail": _detail(False, "missing_gted_repository", {}),
            }
            if completed:
                completed(item.task.task_id, results[item.task.task_id])
        return results
    chunks = [
        pending[start : start + max(1, batch_size)]
        for start in range(0, len(pending), max(1, batch_size))
    ]
    partitions = [chunks[index::max(1, workers)] for index in range(max(1, workers))]

    def score_partition(
        partition: list[list[BatchMetricItem]],
    ) -> dict[str, MetricRecord]:
        partition_results: dict[str, MetricRecord] = {}
        if not partition:
            return partition_results
        with PersistentGTEDService(timeout_sec=timeout_sec, batch_size=batch_size) as service:
            for chunk in partition:
                for item, result in service.score_with_isolation(chunk):
                    partition_results[item.task.task_id] = _gted_record(result)
                    partition_results[item.task.task_id]["detail"]["raw"]["projection"] = projections[
                        item.task.task_id
                    ]
                    if completed:
                        completed(
                            item.task.task_id,
                            partition_results[item.task.task_id],
                        )
                if progress:
                    progress(len(chunk))
        return partition_results

    with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
        for partition_results in executor.map(score_partition, partitions):
            results.update(partition_results)
    return results


def evaluate_leanscorer_batch(
    items: list[BatchMetricItem], *, disabled: bool, timeout_sec: float
) -> dict[str, MetricRecord]:
    results: dict[str, MetricRecord] = {}
    for item in items:
        reason = _skip_reason(item)
        if reason:
            result = {"value": None, "detail": _detail(False, reason, {})}
        elif disabled:
            result = {
                "value": None,
                "detail": _detail(False, "disabled_by_configuration", {}),
            }
        else:
            scored = run_mathesis_leanscorer(
                item.task.input, item.output.output, timeout_sec=timeout_sec
            )
            score = scored.metrics.get("score") if scored.available else None
            available = scored.available and isinstance(score, (int, float, bool))
            result = {
                "value": score if available else None,
                "detail": _detail(
                    available,
                    scored.reason if not available else "",
                    scored.metrics,
                ),
            }
        results[item.task.task_id] = result
    return results


def assemble_lean_metrics(
    item: BatchMetricItem,
    typecheck: MetricRecord,
    beq: MetricRecord,
    gted: MetricRecord,
    leanscorer: MetricRecord,
    *,
    fast: MetricRecord | None = None,
    lean_workspace: Path | None = None,
    timeout_sec: float = 30.0,
    common_metrics_only: bool = False,
) -> dict[str, Any]:
    tc_value = typecheck["value"]
    gted_value = gted["value"]
    semantic = (
        float(gted_value) >= SIGNAL_COVERAGE_GTED_THRESHOLD
        if isinstance(gted_value, (int, float)) and not isinstance(gted_value, bool)
        and 0 <= float(gted_value) <= 1
        else None
    )
    if tc_value is None or semantic is None:
        cell = "unavailable"
    elif tc_value and semantic:
        cell = "TS"
    elif not tc_value and semantic:
        cell = "TO"
    elif tc_value and not semantic:
        cell = "SO"
    else:
        cell = "BF"
    signal_available = cell != "unavailable"
    if _skip_reason(item):
        signal_reason = _skip_reason(item)
    elif tc_value is None:
        signal_reason = "typecheck_unavailable"
    elif semantic is None:
        gted_reason = gted["detail"]["reason"]
        signal_reason = f"gted_unavailable:{gted_reason}" if gted_reason else "gted_unavailable"
    else:
        signal_reason = ""
    if fast is not None and isinstance(fast.get("value"), dict):
        fast_metrics = dict(fast["value"])
        fast_details = fast.get("detail") if isinstance(fast.get("detail"), dict) else {}
    else:
        fast_metrics = compute_fast_metrics(
            item.task,
            item.output.output,
            lean_workspace=lean_workspace,
            timeout_sec=timeout_sec,
        )
        fast_details = fast_metrics.pop("metric_details")
    result = {
        "typecheck_ok": tc_value,
        **fast_metrics,
        "beq": beq["value"],
        "gted": gted_value,
        "leanscorer": leanscorer["value"],
        "signal_coverage_cell": cell,
        "metric_details": {
            **fast_details,
            "beq": beq["detail"],
            "gted": gted["detail"],
            "leanscorer": leanscorer["detail"],
            "signal_coverage_cell": _detail(
                signal_available,
                signal_reason,
                {
                    "semantic_judge": "gted",
                    "gted_score": gted_value,
                    "gted_threshold": SIGNAL_COVERAGE_GTED_THRESHOLD,
                    "semantic_equivalent": semantic,
                    "typecheck_ok": tc_value,
                },
            ),
        },
    }
    if common_metrics_only:
        result.pop("leanscorer", None)
        result["metric_details"].pop("leanscorer", None)
    return result
