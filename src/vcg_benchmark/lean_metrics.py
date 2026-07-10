"""Paper-grounded Lean SpecGen metrics.

Lean metrics come from a mix of local checking, optional command-line scorers,
and optional imported research implementations. Every unavailable optional
metric returns `None` plus a reason in `metric_details`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .agents import AgentOutput
from .external_metrics import configured_command, run_external_metric
from .gted_adapter import run_gted_library
from .lean import analyze_lean
from .mathesis_adapter import run_mathesis_leanscorer
from .tasks import SpecGenTask

LEAN_METRIC_NAMES = [
    "typecheck_ok",
    "beq",
    "gted",
    "leanscorer",
    "proofscore",
    "signal_coverage_cell",
]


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
    lean_proofscore_command: str | None = None,
) -> dict[str, Any]:
    """Compute only the Lean metrics from the paper-grounded list."""
    prediction = analyze_lean(
        output.output,
        role="prediction",
        timeout_sec=timeout_sec,
        lean_workspace=lean_workspace,
    )
    # BEq is command-only until a callable public BEq+ implementation is
    # available. Missing configuration is reported, not raised, so a run can
    # still collect typecheck and other metrics.
    beq = run_external_metric(
        command=configured_command(lean_beq_command, "VCG_LEAN_BEQ_COMMAND"),
        metric_name="beq",
        reference=task.reference,
        prediction=output.output,
        timeout_sec=timeout_sec,
        input_text=task.input,
        metadata=task.metadata,
    )
    beq_score = _score_from_external(beq.metrics) if beq.available else None
    # GTED can either be supplied as a command or loaded from a local checkout
    # of the official implementation.
    if lean_gted_command or configured_command(None, "VCG_LEAN_GTED_COMMAND"):
        gted_external = run_external_metric(
            command=configured_command(lean_gted_command, "VCG_LEAN_GTED_COMMAND"),
            metric_name="gted",
            reference=task.reference,
            prediction=output.output,
            timeout_sec=timeout_sec,
            input_text=task.input,
            metadata=task.metadata,
        )
        gted_available = gted_external.available
        gted_metrics = gted_external.metrics
        gted_reason = gted_external.reason
    else:
        gted_library = run_gted_library(task.reference, output.output)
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
    leanscorer_command = configured_command(lean_leanscorer_command, "VCG_LEANSCORER_COMMAND")
    # LeanScorer follows the same pattern: command override first, then the
    # local Mathesis adapter if its repository and API settings are present.
    if leanscorer_command:
        leanscorer = run_external_metric(
            command=leanscorer_command,
            metric_name="leanscorer",
            reference=task.reference,
            prediction=output.output,
            timeout_sec=timeout_sec,
            input_text=task.input,
            metadata=task.metadata,
        )
        leanscorer_available = leanscorer.available
        leanscorer_metrics = leanscorer.metrics
        leanscorer_reason = leanscorer.reason
    else:
        leanscorer_library = run_mathesis_leanscorer(task.input, output.output)
        leanscorer_available = leanscorer_library.available
        leanscorer_metrics = leanscorer_library.metrics
        leanscorer_reason = leanscorer_library.reason
    leanscorer_score = _score_from_external(leanscorer_metrics) if leanscorer_available else None
    # ProofScore requires proof-graph metadata that the bundled SpecGen rows do
    # not always include. Without it, the metric is explicitly unavailable.
    if "proof_dag" in task.metadata or "proof_steps" in task.metadata:
        proofscore = run_external_metric(
            command=configured_command(lean_proofscore_command, "VCG_PROOFSCORE_COMMAND"),
            metric_name="proofscore",
            reference=task.reference,
            prediction=output.output,
            timeout_sec=timeout_sec,
            input_text=task.input,
            metadata=task.metadata,
        )
        proofscore_available = proofscore.available
        proofscore_score = _score_from_external(proofscore.metrics) if proofscore.available else None
        proofscore_reason = proofscore.reason
        proofscore_metrics = proofscore.metrics
    else:
        proofscore_available = False
        proofscore_score = None
        proofscore_reason = "missing_proof_dag_metadata"
        proofscore_metrics = {}
    beq_equivalent = beq.metrics.get("beq_equivalent", beq.metrics.get("equivalent"))
    if not isinstance(beq_equivalent, bool):
        beq_equivalent = None
    return {
        "typecheck_ok": prediction.compile_ok,
        "beq": beq_score,
        "gted": gted_score,
        "leanscorer": leanscorer_score,
        "proofscore": proofscore_score,
        "signal_coverage_cell": _signal_coverage_cell(prediction.compile_ok, beq_equivalent),
        "metric_details": {
            "beq": _detail(beq.available, beq.reason, beq.metrics),
            "gted": _detail(gted_available, gted_reason, gted_metrics),
            "leanscorer": _detail(leanscorer_available, leanscorer_reason, leanscorer_metrics),
            "proofscore": _detail(proofscore_available, proofscore_reason, proofscore_metrics),
        },
    }
