"""Adapters for optional external metric implementations.

Several paper metrics are easiest to integrate as separate commands. This
module defines the small JSON-over-stdin contract those commands should follow
and normalizes their success/failure into `ExternalMetricResult`.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
from typing import Any


@dataclass(frozen=True)
class ExternalMetricResult:
    """Normalized result from an optional external metric command."""

    available: bool
    metrics: dict[str, Any]
    reason: str = ""

    def to_json(self) -> dict[str, Any]:
        """Return a JSON-serializable payload."""
        return asdict(self)


def configured_command(explicit: str | None, env_name: str) -> str | None:
    """Return an explicit command or an environment-configured command.

    CLI flags win over environment variables so one run can override local
    defaults without mutating the shell environment.
    """
    return explicit or os.environ.get(env_name)


def run_external_metric(
    *,
    command: str | None,
    metric_name: str,
    reference: str,
    prediction: str,
    timeout_sec: float,
    input_text: str = "",
    metadata: dict[str, Any] | None = None,
) -> ExternalMetricResult:
    """Run an optional external metric command with JSON stdin/stdout.

    Commands receive a JSON task on stdin and should emit a JSON object. The object may
    contain either a top-level "metrics" object or metric fields directly.
    """
    if not command:
        return ExternalMetricResult(False, {}, "not_configured")
    command_parts = shlex.split(command)
    if not command_parts:
        return ExternalMetricResult(False, {}, "empty_command")
    executable = command_parts[0]
    # Fail fast with a structured reason when a command is not installed. That
    # makes optional metrics visible in `metric_details` without aborting a run.
    executable_path = Path(executable)
    explicit_path = executable_path.is_absolute() or "/" in executable
    if explicit_path and not executable_path.exists():
        return ExternalMetricResult(False, {}, f"command_not_found:{executable}")
    if not explicit_path and shutil.which(executable) is None:
        return ExternalMetricResult(False, {}, f"command_not_found:{executable}")
    payload = json.dumps(
        {
            "metric": metric_name,
            "input": input_text,
            "reference": reference,
            "prediction": prediction,
            "metadata": metadata or {},
        },
        sort_keys=True,
    )
    try:
        proc = subprocess.run(
            command_parts,
            input=payload,
            text=True,
            capture_output=True,
            timeout=timeout_sec,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return ExternalMetricResult(False, {}, "timeout")
    if proc.returncode != 0:
        reason = (proc.stderr or proc.stdout or f"exit_code:{proc.returncode}").strip()
        return ExternalMetricResult(False, {}, reason[:500])
    try:
        parsed = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return ExternalMetricResult(False, {}, "malformed_json")
    if not isinstance(parsed, dict):
        return ExternalMetricResult(False, {}, "json_not_object")
    # Accept either {"metrics": {...}} or a bare metric object to keep adapters
    # easy to write during experiments.
    metrics = parsed.get("metrics", parsed)
    if not isinstance(metrics, dict):
        return ExternalMetricResult(False, {}, "metrics_not_object")
    return ExternalMetricResult(True, metrics)
