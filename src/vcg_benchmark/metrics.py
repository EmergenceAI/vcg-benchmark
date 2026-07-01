"""Backend-aware SpecGen metric dispatch."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from .agents import AgentOutput
from .dafny_metrics import DAFNY_METRIC_NAMES, compute_dafny_metrics
from .lean_metrics import LEAN_METRIC_NAMES, compute_lean_metrics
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
) -> dict[str, Any]:
    """Compute metrics for the task backend."""
    if task.backend == "lean":
        return compute_lean_metrics(
            task,
            output,
            timeout_sec=timeout_sec,
            lean_workspace=lean_workspace,
        )
    return compute_dafny_metrics(task, output, timeout_sec=timeout_sec)
