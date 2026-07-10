"""Backend-aware SpecGen metric dispatch.

The rest of the harness calls `compute_metrics` once per result row. Backend
specific logic stays in `dafny_metrics.py` and `lean_metrics.py`, while this
module preserves the shared public API.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from .agents import AgentOutput
from .dafny_metrics import DAFNY_METRIC_NAMES, compute_dafny_metrics
from .lean_metrics import LEAN_METRIC_NAMES, compute_lean_metrics
from .metric_catalog import metric_catalog, metric_catalog_json
from .tasks import SpecGenTask

Backend = Literal["dafny", "lean"]

METRIC_NAMES_BY_BACKEND: dict[Backend, list[str]] = {
    "dafny": DAFNY_METRIC_NAMES,
    "lean": LEAN_METRIC_NAMES,
}

# Backward-compatible default for callers that imported METRIC_NAMES directly.
METRIC_NAMES = DAFNY_METRIC_NAMES


def metric_names(backend: Backend = "dafny") -> list[str]:
    """Return metric names for a benchmark backend."""
    return METRIC_NAMES_BY_BACKEND[backend]


def compute_metrics(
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
    """Compute metrics for the task backend.

    Optional Lean metric commands are threaded through here so the CLI and
    report runner do not need to know which Lean metrics are external.
    """
    if task.backend == "lean":
        return compute_lean_metrics(
            task,
            output,
            timeout_sec=timeout_sec,
            lean_workspace=lean_workspace,
            lean_beq_command=lean_beq_command,
            lean_gted_command=lean_gted_command,
            lean_leanscorer_command=lean_leanscorer_command,
            lean_proofscore_command=lean_proofscore_command,
        )
    return compute_dafny_metrics(task, output, timeout_sec=timeout_sec)


__all__ = [
    "Backend",
    "METRIC_NAMES",
    "METRIC_NAMES_BY_BACKEND",
    "compute_metrics",
    "metric_catalog",
    "metric_catalog_json",
    "metric_names",
]
