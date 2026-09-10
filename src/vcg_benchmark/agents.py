"""Black-box subprocess agent interface.

The benchmark deliberately treats model runners as opaque processes. This file
is the only place that knows how to call an agent: serialize one task to JSON,
feed it to stdin, and normalize whatever comes back into `AgentOutput`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
import subprocess
import time
from typing import Any, Sequence

from .tasks import AgentTask


@dataclass(frozen=True)
class AgentOutput:
    """Normalized output returned by an evaluated agent."""

    output: str
    raw_output: str = ""
    provider_response: dict[str, Any] | list[Any] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    error: str = ""
    latency_sec: float = 0.0


@dataclass(frozen=True)
class SubprocessAgent:
    """Invoke an external command using one JSON task over stdin."""

    command: Sequence[str]
    name: str = "subprocess-agent"
    version: str = "dev"
    timeout_sec: float = 600.0

    def run(self, task: AgentTask) -> AgentOutput:
        """Run the agent command and parse raw-text or JSON output.

        Agent authors can return either plain formal source or a JSON object
        with an `output` field. The latter is useful when an agent wants to
        attach extra metadata such as model name, retry count, or token usage.
        """
        if not isinstance(task, AgentTask):
            raise TypeError("SubprocessAgent.run requires AgentTask; pass eval_task.agent_task")
        started = time.monotonic()
        try:
            proc = subprocess.run(
                list(self.command),
                input=json.dumps(task.to_json(), sort_keys=True),
                text=True,
                encoding="utf-8",
                errors="replace",
                env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"},
                capture_output=True,
                timeout=self.timeout_sec,
                check=False,
            )
        except Exception as exc:
            return AgentOutput(output="", error=str(exc), latency_sec=round(time.monotonic() - started, 4))

        latency = round(time.monotonic() - started, 4)
        metadata: dict[str, Any] = {
            "returncode": proc.returncode,
            "command": list(self.command),
        }
        # Keep stderr for debugging, but cap it so a bad agent cannot make a
        # single result row huge.
        if proc.stderr:
            metadata["stderr"] = proc.stderr[-4000:]
        raw = proc.stdout
        if proc.returncode != 0:
            return AgentOutput(
                output="",
                raw_output=raw,
                metadata=metadata,
                error=f"agent exited {proc.returncode}",
                latency_sec=latency,
            )
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            return AgentOutput(output=raw, raw_output=raw, metadata=metadata, latency_sec=latency)
        if not isinstance(payload, dict):
            return AgentOutput(output=str(payload), raw_output=raw, metadata=metadata, latency_sec=latency)
        agent_meta = payload.get("metadata", {})
        if isinstance(agent_meta, dict):
            metadata.update(agent_meta)
        return AgentOutput(
            output=str(payload.get("output", "")),
            raw_output=str(payload.get("raw_output", raw)),
            provider_response=payload.get("provider_response"),
            metadata=metadata,
            error=str(payload.get("error", "")),
            latency_sec=latency,
        )
