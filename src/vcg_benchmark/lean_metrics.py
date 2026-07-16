"""Paper-grounded Lean SpecGen metrics.

Lean metrics come from a mix of local checking, optional command-line scorers,
and optional imported research implementations. Every unavailable optional
metric returns `None` plus a reason in `metric_details`.
"""

from __future__ import annotations

from pathlib import Path
import os
from typing import Any

from .agents import AgentOutput
from .external_metrics import configured_command, run_external_metric
from .gted_adapter import run_gted_library
from .lean import analyze_lean
from .leaninteract_adapter import run_leaninteract_beq_plus
from .mathesis_adapter import run_mathesis_leanscorer
from .tasks import SpecGenTask

LEAN_METRIC_NAMES = [
    "typecheck_ok",
    "beq",
    "gted",
    "leanscorer",
    "signal_coverage_cell",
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
    if semantic_equivalent is None:
        return "unavailable"
    type_ok = typechecks is True
    semantic_ok = semantic_equivalent is True
    if type_ok and semantic_ok:
        return "TS"
    if not type_ok and semantic_ok:
        return "TO"
    if type_ok and not semantic_ok:
        return "SO"
    return "BF"


def compute_lean_metrics(
    task: SpecGenTask,
    output: AgentOutput,
    *,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
    lean_beq_command: str | None = None,
    lean_gted_command: str | None = None,
    lean_leanscorer_command: str | None = None,
) -> dict[str, Any]:
    """Compute only the Lean metrics from the paper-grounded list."""
    skip_reason = "agent_error" if output.error else "empty_prediction" if not output.output.strip() else ""
    if skip_reason:
        typecheck = None if output.error else False
        details = {name: _detail(False, skip_reason, {}) for name in ("beq", "gted", "leanscorer")}
        return {
            "typecheck_ok": typecheck,
            "beq": None,
            "gted": None,
            "leanscorer": None,
            "signal_coverage_cell": "unavailable",
            "metric_details": details,
        }
    typecheck_timeout = _metric_timeout("VCG_LEAN_TYPECHECK_TIMEOUT_SEC", timeout_sec, 60.0)
    beq_timeout = _metric_timeout("VCG_LEAN_BEQ_TIMEOUT_SEC", timeout_sec, 180.0)
    gted_timeout = _metric_timeout("VCG_LEAN_GTED_TIMEOUT_SEC", timeout_sec, 300.0)
    leanscorer_timeout = _metric_timeout("VCG_LEANSCORER_TOTAL_TIMEOUT_SEC", timeout_sec, 300.0)
    prediction = analyze_lean(
        output.output,
        role="prediction",
        timeout_sec=typecheck_timeout,
        lean_workspace=lean_workspace,
    )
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
    # GTED can either be supplied as a command or loaded from a local checkout
    # of the official implementation.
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
    leanscorer_command = configured_command(lean_leanscorer_command, "VCG_LEANSCORER_COMMAND")
    # LeanScorer follows the same pattern: command override first, then the
    # local Mathesis adapter if its repository and API settings are present.
    if leanscorer_command:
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
    beq_equivalent = beq_metrics.get("beq_equivalent", beq_metrics.get("equivalent"))
    if not isinstance(beq_equivalent, bool):
        beq_equivalent = bool(beq_score) if beq_score in {0, 0.0, 1, 1.0} else None
    return {
        "typecheck_ok": prediction.compile_ok,
        "beq": beq_score,
        "gted": gted_score,
        "leanscorer": leanscorer_score,
        "signal_coverage_cell": _signal_coverage_cell(prediction.compile_ok, beq_equivalent),
        "metric_details": {
            "beq": _detail(beq_available, beq_reason, beq_metrics),
            "gted": _detail(gted_available, gted_reason, gted_metrics),
            "leanscorer": _detail(leanscorer_available, leanscorer_reason, leanscorer_metrics),
        },
    }
