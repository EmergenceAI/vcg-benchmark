"""Checkpoint-friendly batched Lean SpecGen metric evaluation."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
from typing import Any, Callable

from .agents import AgentOutput
from .gted_adapter import GTEDResult, default_gted_repo, run_gted_library
from .lean import analyze_lean
from .lean_metrics import SIGNAL_COVERAGE_GTED_THRESHOLD
from .leaninteract_adapter import (
    BEqPlusResult,
    PersistentBEqPlusScorer,
    default_leaninteract_repo,
    run_leaninteract_beq_plus,
)
from .mathesis_adapter import run_mathesis_leanscorer
from .tasks import SpecGenTask


@dataclass(frozen=True)
class BatchMetricItem:
    task: SpecGenTask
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
        item.output.output,
        role="prediction",
        timeout_sec=timeout,
        lean_workspace=workspace,
    )
    return {"value": analysis.compile_ok, "detail": None}


def evaluate_typecheck_batch(
    items: list[BatchMetricItem],
    *,
    workers: int,
    timeout_sec: float,
    lean_workspace: Path | None,
) -> dict[str, MetricRecord]:
    results: dict[str, MetricRecord] = {}
    with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
        futures = {
            executor.submit(_typecheck_record, item, timeout_sec, lean_workspace): item.task.task_id
            for item in items
        }
        for future in as_completed(futures):
            results[futures[future]] = future.result()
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
) -> dict[str, MetricRecord]:
    results: dict[str, MetricRecord] = {}
    pending: list[BatchMetricItem] = []
    for item in items:
        reason = _skip_reason(item)
        if reason:
            results[item.task.task_id] = {
                "value": None,
                "detail": _detail(False, reason, {}),
            }
        else:
            pending.append(item)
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
        return results
    if default_leaninteract_repo() is None:
        for item in pending:
            results[item.task.task_id] = {
                "value": None,
                "detail": _detail(False, "missing_leaninteract_repository", {}),
            }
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

    def __enter__(self) -> "PersistentGTEDService":
        self._start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._stop()

    def _start(self) -> None:
        if self._proc is not None:
            return
        self._proc = subprocess.Popen(
            [sys.executable, "-m", "vcg_benchmark.gted_batch_worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            start_new_session=True,
            bufsize=1,
        )

    def _stop(self) -> None:
        proc, self._proc = self._proc, None
        if proc is None:
            return
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()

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
    timeout_sec: float,
    use_persistent: bool = True,
    progress: Callable[[int], None] | None = None,
) -> dict[str, MetricRecord]:
    results: dict[str, MetricRecord] = {}
    pending: list[BatchMetricItem] = []
    for item in items:
        reason = _skip_reason(item)
        if reason:
            results[item.task.task_id] = {
                "value": None,
                "detail": _detail(False, reason, {}),
            }
        else:
            pending.append(item)
    if not pending:
        return results
    if not use_persistent:
        for item in pending:
            results[item.task.task_id] = _gted_record(
                run_gted_library(
                    item.task.reference, item.output.output, timeout_sec=timeout_sec
                )
            )
            if progress:
                progress(1)
        return results
    if default_gted_repo() is None:
        for item in pending:
            results[item.task.task_id] = {
                "value": None,
                "detail": _detail(False, "missing_gted_repository", {}),
            }
        return results
    with PersistentGTEDService(timeout_sec=timeout_sec, batch_size=batch_size) as service:
        for start in range(0, len(pending), max(1, batch_size)):
            chunk = pending[start : start + max(1, batch_size)]
            for item, result in service.score_with_isolation(chunk):
                results[item.task.task_id] = _gted_record(result)
            if progress:
                progress(len(chunk))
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
    return {
        "typecheck_ok": tc_value,
        "beq": beq["value"],
        "gted": gted_value,
        "leanscorer": leanscorer["value"],
        "signal_coverage_cell": cell,
        "metric_details": {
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
