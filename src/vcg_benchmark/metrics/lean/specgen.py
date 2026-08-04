"""Paper-grounded Lean SpecGen metrics.

Lean metrics come from a mix of local checking, optional command-line scorers,
and optional imported research implementations. Every unavailable optional
metric returns `None` plus a reason in `metric_details`.
"""

from __future__ import annotations

from pathlib import Path
import os
from typing import Any, Callable

from ...agents import AgentOutput
from ...lean import analyze_lean
from ...tasks import SpecGenTask
from ..external import configured_command, run_external_metric
from .adapters.gted import run_gted_library
from .adapters.leaninteract import run_leaninteract_beq_plus
from .adapters.mathesis import run_mathesis_leanscorer
from .fast import compute_fast_metrics

LEAN_METRIC_NAMES = [
    "typecheck_ok",
    "normalized_exact_match",
    "signature_f1",
    "logical_atom_f1",
    "positive_test_recall",
    "negative_test_rejection",
    "behavioral_balanced_accuracy",
    "soundness_status",
    "completeness_status",
    "verina_pass_at_1",
    "evaluation_time_sec",
    "beq",
    "gted",
    "leanscorer",
    "signal_coverage_cell",
]

SIGNAL_COVERAGE_GTED_THRESHOLD = 0.5
FAST_METRIC_NAMES = [
    "normalized_exact_match",
    "signature_f1",
    "logical_atom_f1",
    "positive_test_recall",
    "negative_test_rejection",
    "behavioral_balanced_accuracy",
    "soundness_status",
    "completeness_status",
    "verina_pass_at_1",
    "evaluation_time_sec",
]


def _metric_timeout(env_name: str, requested: float, practical_minimum: float) -> float:
    """Return a metric-specific budget, with an explicit env override."""
    configured = os.environ.get(env_name, "").strip()
    if configured:
        return float(configured)
    return max(requested, practical_minimum)


def _score_from_external(metrics: dict[str, Any]) -> float | int | bool | None:
    """Extract a conventional scalar from several external metric schemas."""
    for name in ("score", "similarity", "value"):
        value = metrics.get(name)
        if isinstance(value, (int, float, bool)):
            return value
    equivalent = metrics.get("equivalent")
    if isinstance(equivalent, bool):
        return 1.0 if equivalent else 0.0
    return None


def _detail(available: bool, reason: str, metrics: dict[str, Any]) -> dict[str, Any]:
    """Normalize adapter metadata for the `metric_details` payload."""
    return {
        "available": available,
        "reason": "" if available else reason,
        "raw": metrics,
    }


def _signal_coverage_cell(typechecks: bool | None, semantic_equivalent: bool | None) -> str:
    """Map typecheck/semantic success into the paper's coverage cell labels."""
    if typechecks is None or semantic_equivalent is None:
        return "unavailable"
    if typechecks and semantic_equivalent:
        return "TS"
    if not typechecks and semantic_equivalent:
        return "TO"
    if typechecks and not semantic_equivalent:
        return "SO"
    return "BF"


def _gted_equivalent(score: float | int | bool | None) -> bool | None:
    """Apply the Signal-Coverage paper's calibrated GTED threshold."""
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        return None
    numeric = float(score)
    if not 0.0 <= numeric <= 1.0:
        return None
    return numeric >= SIGNAL_COVERAGE_GTED_THRESHOLD


def compute_lean_metrics(
    task: SpecGenTask,
    output: AgentOutput,
    *,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
    lean_beq_command: str | None = None,
    lean_gted_command: str | None = None,
    lean_leanscorer_command: str | None = None,
    disable_leanscorer: bool = False,
    progress: Callable[[str, str, Any, int, int], None] | None = None,
) -> dict[str, Any]:
    """Compute only the Lean metrics from the paper-grounded list."""
    completed_metrics = 0
    total_metrics = len(LEAN_METRIC_NAMES)

    def metric_started(name: str) -> None:
        if progress:
            progress("start", name, None, completed_metrics, total_metrics)

    def metric_completed(name: str, value: Any) -> None:
        nonlocal completed_metrics
        completed_metrics += 1
        if progress:
            progress("complete", name, value, completed_metrics, total_metrics)

    skip_reason = "agent_error" if output.error else "empty_prediction" if not output.output.strip() else ""
    if skip_reason:
        typecheck = None if output.error else False
        unavailable_names = (
            "positive_test_recall", "negative_test_rejection",
            "behavioral_balanced_accuracy", "soundness_status",
            "completeness_status", "verina_pass_at_1", "beq", "gted", "leanscorer",
        )
        details = {name: _detail(False, skip_reason, {}) for name in unavailable_names}
        details["signal_coverage_cell"] = _detail(
            False,
            skip_reason,
            {
                "semantic_judge": "gted",
                "gted_threshold": SIGNAL_COVERAGE_GTED_THRESHOLD,
            },
        )
        skipped_metrics = {
            "typecheck_ok": typecheck,
            "normalized_exact_match": False,
            "signature_f1": 0.0,
            "logical_atom_f1": 0.0,
            "positive_test_recall": None,
            "negative_test_rejection": None,
            "behavioral_balanced_accuracy": None,
            "soundness_status": "unavailable",
            "completeness_status": "unavailable",
            "verina_pass_at_1": None,
            "evaluation_time_sec": 0.0,
            "beq": None,
            "gted": None,
            "leanscorer": None,
            "signal_coverage_cell": "unavailable",
            "metric_details": details,
        }
        for name in LEAN_METRIC_NAMES:
            metric_started(name)
            metric_completed(name, skipped_metrics[name])
        return skipped_metrics
    typecheck_timeout = _metric_timeout("VCG_LEAN_TYPECHECK_TIMEOUT_SEC", timeout_sec, 60.0)
    beq_timeout = _metric_timeout("VCG_LEAN_BEQ_TIMEOUT_SEC", timeout_sec, 180.0)
    gted_timeout = _metric_timeout("VCG_LEAN_GTED_TIMEOUT_SEC", timeout_sec, 300.0)
    leanscorer_timeout = _metric_timeout("VCG_LEANSCORER_TOTAL_TIMEOUT_SEC", timeout_sec, 300.0)
    metric_started("typecheck_ok")
    prediction = analyze_lean(
        output.output,
        role="prediction",
        timeout_sec=typecheck_timeout,
        lean_workspace=lean_workspace,
    )
    metric_completed("typecheck_ok", prediction.compile_ok)
    fast_metrics = compute_fast_metrics(
        task,
        output.output,
        lean_workspace=lean_workspace,
        timeout_sec=timeout_sec,
    )
    fast_details = fast_metrics.pop("metric_details")
    for name in FAST_METRIC_NAMES:
        metric_started(name)
        metric_completed(name, fast_metrics[name])
    metric_started("beq")
    beq_command = configured_command(lean_beq_command, "VCG_LEAN_BEQ_COMMAND")
    if beq_command:
        beq = run_external_metric(
            command=beq_command,
            metric_name="beq_plus",
            reference=task.reference,
            prediction=output.output,
            timeout_sec=beq_timeout,
            input_text=task.input,
            metadata=task.metadata,
        )
        beq_available = beq.available
        beq_metrics = beq.metrics
        beq_reason = beq.reason
    else:
        beq_library = run_leaninteract_beq_plus(
            task.reference,
            output.output,
            timeout_sec=beq_timeout,
            lean_workspace=lean_workspace,
        )
        beq_available = beq_library.available
        beq_metrics = beq_library.metrics
        beq_reason = beq_library.reason
    beq_score = _score_from_external(beq_metrics) if beq_available else None
    if beq_available and beq_score is None:
        beq_available = False
        beq_reason = "missing_numeric_score"
    metric_completed("beq", beq_score)
    # GTED can either be supplied as a command or loaded from a local checkout
    # of the official implementation.
    metric_started("gted")
    if lean_gted_command or configured_command(None, "VCG_LEAN_GTED_COMMAND"):
        gted_external = run_external_metric(
            command=configured_command(lean_gted_command, "VCG_LEAN_GTED_COMMAND"),
            metric_name="gted",
            reference=task.reference,
            prediction=output.output,
            timeout_sec=gted_timeout,
            input_text=task.input,
            metadata=task.metadata,
        )
        gted_available = gted_external.available
        gted_metrics = gted_external.metrics
        gted_reason = gted_external.reason
    else:
        gted_library = run_gted_library(task.reference, output.output, timeout_sec=gted_timeout)
        gted_available = gted_library.available
        gted_metrics = gted_library.metrics
        gted_reason = gted_library.reason
    gted_score = None
    for name in ("gted", "gted_similarity", "similarity", "score"):
        if name in gted_metrics:
            gted_score = gted_metrics[name]
            break
    if not isinstance(gted_score, (int, float, bool)):
        gted_score = None
    if gted_available and gted_score is None:
        gted_available = False
        gted_reason = "missing_numeric_score"
    metric_completed("gted", gted_score)
    metric_started("leanscorer")
    leanscorer_command = configured_command(lean_leanscorer_command, "VCG_LEANSCORER_COMMAND")
    # LeanScorer follows the same pattern: an explicit disable first, then a
    # command override, then the local Mathesis adapter. The disable is useful
    # for runs that must guarantee no metric-triggered LLM requests.
    if disable_leanscorer:
        leanscorer_available = False
        leanscorer_metrics = {}
        leanscorer_reason = "disabled_by_configuration"
    elif leanscorer_command:
        leanscorer = run_external_metric(
            command=leanscorer_command,
            metric_name="leanscorer",
            reference=task.reference,
            prediction=output.output,
            timeout_sec=leanscorer_timeout,
            input_text=task.input,
            metadata=task.metadata,
        )
        leanscorer_available = leanscorer.available
        leanscorer_metrics = leanscorer.metrics
        leanscorer_reason = leanscorer.reason
    else:
        leanscorer_library = run_mathesis_leanscorer(
            task.input, output.output, timeout_sec=leanscorer_timeout
        )
        leanscorer_available = leanscorer_library.available
        leanscorer_metrics = leanscorer_library.metrics
        leanscorer_reason = leanscorer_library.reason
    leanscorer_score = _score_from_external(leanscorer_metrics) if leanscorer_available else None
    if leanscorer_available and leanscorer_score is None:
        leanscorer_available = False
        leanscorer_reason = "missing_numeric_score"
    metric_completed("leanscorer", leanscorer_score)
    metric_started("signal_coverage_cell")
    gted_equivalent = _gted_equivalent(gted_score)
    signal_cell = _signal_coverage_cell(prediction.compile_ok, gted_equivalent)
    signal_available = signal_cell != "unavailable"
    if prediction.compile_ok is None:
        signal_reason = "typecheck_unavailable"
    elif gted_equivalent is None:
        signal_reason = f"gted_unavailable:{gted_reason}" if gted_reason else "gted_unavailable"
    else:
        signal_reason = ""
    metric_completed("signal_coverage_cell", signal_cell)
    return {
        "typecheck_ok": prediction.compile_ok,
        **fast_metrics,
        "beq": beq_score,
        "gted": gted_score,
        "leanscorer": leanscorer_score,
        "signal_coverage_cell": signal_cell,
        "metric_details": {
            **fast_details,
            "beq": _detail(beq_available, beq_reason, beq_metrics),
            "gted": _detail(gted_available, gted_reason, gted_metrics),
            "leanscorer": _detail(leanscorer_available, leanscorer_reason, leanscorer_metrics),
            "signal_coverage_cell": _detail(
                signal_available,
                signal_reason,
                {
                    "semantic_judge": "gted",
                    "gted_score": gted_score,
                    "gted_threshold": SIGNAL_COVERAGE_GTED_THRESHOLD,
                    "semantic_equivalent": gted_equivalent,
                    "typecheck_ok": prediction.compile_ok,
                },
            ),
        },
    }
