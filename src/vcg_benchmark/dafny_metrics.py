"""Paper-grounded Dafny SpecGen metrics.

The public output here is intentionally small and aligned with the metric
catalog. Richer tool output is nested under `metric_details` so dashboards and
summaries can stay stable while adapters evolve.
"""

from __future__ import annotations

from typing import Any

from .agents import AgentOutput
from .dafny import analyze_dafny
from .tasks import SpecGenTask
from .veriequiv_adapter import compute_veriequiv_score

DAFNY_METRIC_NAMES = [
    "typecheck_ok",
    "verify_ok",
    "equivalence_score",
    "vdr",
]


def _metadata_has_any(metadata: dict[str, Any], names: tuple[str, ...]) -> bool:
    """Return whether a task advertises any artifact needed by a metric."""
    return any(name in metadata and metadata[name] for name in names)


def compute_dafny_metrics(
    task: SpecGenTask,
    output: AgentOutput,
    *,
    timeout_sec: float = 30.0,
) -> dict[str, Any]:
    """Compute only the Dafny metrics from the paper-grounded list."""
    skip_reason = "agent_error" if output.error else "empty_prediction" if not output.output.strip() else ""
    if skip_reason:
        return {
            "typecheck_ok": None if output.error else False,
            "verify_ok": None if output.error else False,
            "equivalence_score": None,
            "vdr": None,
            "metric_details": {
                "equivalence_score": {"available": False, "reason": skip_reason},
                "vdr": {"available": False, "reason": skip_reason},
            },
        }
    prediction = analyze_dafny(output.output, role="prediction", timeout_sec=timeout_sec)
    # VeriEquiv's reverse harness is only meaningful after ordinary Dafny
    # verification succeeds, so the forward result is passed in explicitly.
    equivalence = compute_veriequiv_score(
        prediction.source_text,
        forward_verify_ok=prediction.verify_ok,
        timeout_sec=timeout_sec,
    )
    has_mutants = _metadata_has_any(
        task.metadata,
        ("mutants", "mutant_paths", "variants", "variant_paths"),
    )
    vdr_skip = "missing_vdr_library" if has_mutants else "missing_mutant_artifacts"
    return {
        "typecheck_ok": prediction.compile_ok,
        "verify_ok": prediction.verify_ok,
        "equivalence_score": equivalence.score,
        "vdr": None,
        "metric_details": {
            "equivalence_score": {
                "available": equivalence.available,
                "reason": equivalence.reason,
                "implementation": "PunyGoood/VeriEquivBench metrics/equiv_reward.py",
                "details": equivalence.details or {},
            },
            "vdr": {
                "available": False,
                "reason": vdr_skip,
                "implementation": "paper VDR/variant-discriminative-rate implementation",
            },
        },
    }
