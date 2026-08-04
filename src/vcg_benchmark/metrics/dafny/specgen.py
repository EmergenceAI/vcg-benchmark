"""Paper-grounded Dafny SpecGen metrics.

The public output here is intentionally small and aligned with the metric
catalog. Richer tool output is nested under `metric_details` so dashboards and
summaries can stay stable while adapters evolve.
"""

from __future__ import annotations

import os
from typing import Any

from ...agents import AgentOutput
from ...dafny import analyze_dafny
from ...tasks import SpecGenTask
from .adapters.veriequiv import compute_veriequiv_score

DAFNY_METRIC_NAMES = [
    "typecheck_ok",
    "verify_ok",
    "equivalence_score",
]


def _metric_timeout(env_name: str, requested: float, practical_minimum: float) -> float:
    """Return a Dafny metric budget, with an explicit environment override."""
    configured = os.environ.get(env_name, "").strip()
    if configured:
        return float(configured)
    return max(requested, practical_minimum)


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
            "metric_details": {
                "equivalence_score": {"available": False, "reason": skip_reason},
            },
        }
    format_timeout = _metric_timeout("VCG_DAFNY_FORMAT_TIMEOUT_SEC", timeout_sec, 30.0)
    resolve_timeout = _metric_timeout("VCG_DAFNY_RESOLVE_TIMEOUT_SEC", timeout_sec, 60.0)
    verify_timeout = _metric_timeout("VCG_DAFNY_VERIFY_TIMEOUT_SEC", timeout_sec, 120.0)
    equivalence_timeout = _metric_timeout("VCG_DAFNY_EQUIV_TIMEOUT_SEC", timeout_sec, 120.0)
    prediction = analyze_dafny(
        output.output,
        role="prediction",
        timeout_sec=timeout_sec,
        format_timeout_sec=format_timeout,
        resolve_timeout_sec=resolve_timeout,
        verify_timeout_sec=verify_timeout,
    )
    # VeriEquiv's reverse harness is only meaningful after ordinary Dafny
    # verification succeeds. Prefer Dafny's own formatted representation so
    # the upstream regex parser is not sensitive to valid one-line layouts.
    equivalence = compute_veriequiv_score(
        prediction.formatted_text or prediction.source_text,
        forward_verify_ok=prediction.verify_ok,
        timeout_sec=equivalence_timeout,
    )
    return {
        "typecheck_ok": prediction.compile_ok,
        "verify_ok": prediction.verify_ok,
        "equivalence_score": equivalence.score,
        "metric_details": {
            "equivalence_score": {
                "available": equivalence.available,
                "reason": equivalence.reason,
                "implementation": "PunyGoood/VeriEquivBench metrics/equiv_reward.py",
                "details": equivalence.details or {},
            },
        },
    }
