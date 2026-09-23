"""Two-phase checkpointed runner for Lean SpecGen."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from dataclasses import asdict, replace
import ast
from datetime import datetime, timezone
import hashlib
import inspect
import json
import os
from pathlib import Path
import shutil
import random
import re
import sys
import threading
import time
from typing import Any

from tqdm import tqdm

from .agents import AgentOutput, SubprocessAgent
from .metrics.lean.batch import (
    BatchMetricItem,
    assemble_lean_metrics,
    evaluate_beq_batch,
    evaluate_fast_batch,
    evaluate_gted_batch,
    evaluate_leanscorer_batch,
    evaluate_typecheck_batch,
)
from .reports import (
    AuthenticationError,
    BenchmarkReport,
    BenchmarkResult,
    is_authentication_error,
    write_reports,
)
from .tasks import AGENT_PROTOCOL_VERSION, EvalTask
from .metrics.lean.profiles import is_common_profile, validate_profile
from .metrics.lean.projection import MATHLIB_CONTEXT_FINGERPRINT


class IncompatibleCheckpointError(RuntimeError):
    """Existing checkpoint state belongs to a different benchmark run."""


def _stable_hash(value: Any) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _load_jsonl(path: Path) -> dict[str, dict[str, Any]]:
    if not path.is_file():
        return {}
    rows: dict[str, dict[str, Any]] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            if index == len(lines) - 1:
                break
            raise
        rows[str(row["task_id"])] = row
    return rows


def _load_generation_cache(path: Path, generation_identity: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Load the latest successful record for the requested identity.

    A run directory can contain historical records from multiple model/region
    configurations. Filter before deduplicating so an incompatible later run
    cannot shadow an older compatible success.
    """
    rows: dict[str, dict[str, Any]] = {}
    if not path.is_file():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if (row.get("status") == "success" and
                row.get("generation_identity") == generation_identity):
            rows[str(row["task_id"])] = row
    return rows


_JSONL_LOCK = threading.Lock()

def _append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with _JSONL_LOCK, path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def _compact_jsonl(path: Path) -> None:
    """Atomically retain the latest durable record for each task."""
    rows = _load_jsonl(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        for task_id in sorted(rows):
            handle.write(json.dumps(rows[task_id], sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def _detail_placeholder(reason: str) -> dict[str, Any]:
    return {"available": False, "reason": reason, "raw": {}}


_INTENTIONAL_UNAVAILABLE_REASONS = {
    "not_needed_for_this_experiment",
    "disabled_by_configuration",
    "excluded_by_metric_profile",
}


def _warn_unavailable_metrics(
    task_id: str,
    *,
    typecheck: dict[str, Any],
    fast: dict[str, Any],
    beq: dict[str, Any],
    gted: dict[str, Any],
    leanscorer: dict[str, Any],
) -> None:
    """Print one clean warning per row/reason for metrics that were unavailable."""
    failures: dict[str, list[str]] = {}

    def add(name: str, record: dict[str, Any]) -> None:
        detail = record.get("detail")
        if record.get("value") is not None:
            return
        reason = detail.get("reason", "") if isinstance(detail, dict) else ""
        reason = str(reason or "unknown_failure")
        if reason in _INTENTIONAL_UNAVAILABLE_REASONS:
            return
        failures.setdefault(reason, []).append(name)

    add("typecheck_ok", typecheck)
    add("beq", beq)
    add("gted", gted)
    add("leanscorer", leanscorer)

    fast_values = fast.get("value") if isinstance(fast.get("value"), dict) else {}
    fast_details = fast.get("detail") if isinstance(fast.get("detail"), dict) else {}
    for name, detail in fast_details.items():
        if name.startswith("_") or not isinstance(detail, dict):
            continue
        if detail.get("available") is False and fast_values.get(name) in (None, "unavailable"):
            reason = str(detail.get("reason") or "unknown_failure")
            if reason not in _INTENTIONAL_UNAVAILABLE_REASONS:
                failures.setdefault(reason, []).append(name)

    for reason, names in failures.items():
        metric_names = ",".join(sorted(set(names)))
        tqdm.write(
            f"WARNING: row_id={task_id} metric(s)={metric_names} unavailable: {reason}",
            file=sys.stderr,
        )


def _metric_timeout(env_name: str, requested: float, minimum: float) -> float:
    configured = os.environ.get(env_name, "").strip()
    return float(configured) if configured else max(requested, minimum)


def _file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


def _implementation_hash(*objects: Any) -> str:
    return _stable_hash([inspect.getsource(obj) for obj in objects])


from .metrics.lean import fast as _fast_module
from . import processes as _processes_module
from .metrics import external as _external_metric_module
from .metrics.lean import reference_similarity as _reference_similarity_module
from .metrics.lean import preconditions as _preconditions_module
from .metrics.lean import verina as _verina_module
from .metrics.lean import projection as _projection_module
from .metrics.lean.adapters import mathesis as _mathesis_module
from .metrics.lean.adapters import gted as _gted_module
from .metrics.lean.adapters import leaninteract as _beq_module
from . import lean as _lean_module
from . import lean_session as _lean_session_module

_METRIC_IMPLEMENTATION_HASHES = {
    "typecheck": _implementation_hash(evaluate_typecheck_batch, _lean_module,
                                       _lean_session_module, _processes_module),
    "fast": _implementation_hash(
        evaluate_fast_batch, _fast_module, _reference_similarity_module,
        _preconditions_module, _verina_module, _lean_module, _lean_session_module,
        _processes_module
    ),
    "beq": _implementation_hash(
        evaluate_beq_batch,
        _processes_module, _external_metric_module,
        _beq_module._as_theorem,
        _projection_module.project_specgen_artifact,
    ),
    "gted": _implementation_hash(
        evaluate_gted_batch,
        _processes_module, _external_metric_module,
        _gted_module,
        _projection_module.project_specgen_artifact,
    ),
    "leanscorer": _implementation_hash(
        evaluate_leanscorer_batch, _processes_module, _external_metric_module, _mathesis_module
    ),
}


def _generation_identity(agent: SubprocessAgent) -> dict[str, Any]:
    command_files = [
        Path(part).resolve()
        for part in agent.command
        if str(part).endswith(".py") and Path(part).is_file()
    ]
    provider = os.environ.get("VCG_LLM_PROVIDER", "openai").strip().lower()
    if provider == "openai":
        model = os.environ.get("OPENAI_MODEL", "").strip() or "gpt-5.6"
    else:
        model = (
            os.environ.get("ANTHROPIC_DEFAULT_SONNET_MODEL", "").strip()
            or os.environ.get("CLAUDE_VERTEX_MODEL", "").strip()
            or "claude-sonnet-4-5"
        )
    prompt_constants: dict[str, str] = {}
    for path in command_files:
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            continue
        for node in tree.body:
            if (
                isinstance(node, ast.Assign)
                and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id in {
                    "SYSTEM_PROMPT",
                    "USER_TEMPLATE",
                    "PROOFGEN_SYSTEM_PROMPT",
                    "PROOFGEN_USER_TEMPLATE",
                    "DEFAULT_PROMPT_STYLE",
                }
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                prompt_constants[f"{path}:{node.targets[0].id}"] = node.value.value
    return {
        "agent_protocol_version": AGENT_PROTOCOL_VERSION,
        "agent_name": agent.name,
        "agent_version": agent.version,
        "command": list(agent.command),
        "command_hashes": {str(path): _file_hash(path) for path in command_files},
        "provider_helper_hashes": {
            str(helper): _file_hash(helper)
            for path in command_files
            for helper in (path.parent / "llm_provider.py", path.parent / "dspy_openai_responses.py")
            if helper.is_file()
        },
        "model": model,
        "provider": provider,
        "project": os.environ.get("ANTHROPIC_VERTEX_PROJECT_ID", "aip-claude-code-dev"),
        "region": (
            os.environ.get("ANTHROPIC_VERTEX_REGION", "")
            or os.environ.get("ANTHROPIC_VERTEX_LOCATION", "us-east5")
        ),
        "temperature": os.environ.get("OPENAI_TEMPERATURE", os.environ.get("CLAUDE_VERTEX_TEMPERATURE", "0")),
        "max_tokens": os.environ.get("OPENAI_MAX_OUTPUT_TOKENS", os.environ.get("CLAUDE_VERTEX_MAX_TOKENS", "4096")),
        "max_tokens_ceiling": os.environ.get("OPENAI_MAX_OUTPUT_TOKENS_CEILING", os.environ.get("CLAUDE_VERTEX_MAX_TOKENS_CEILING", "16384")),
        "reasoning_effort": os.environ.get("OPENAI_REASONING_EFFORT", "medium") if provider == "openai" else "",
        "system_prompt_hash": _stable_hash(
            {key: value for key, value in prompt_constants.items() if "SYSTEM_PROMPT" in key}
            or {str(path): _file_hash(path) for path in command_files}
        ),
        "user_template_hash": _stable_hash(
            {key: value for key, value in prompt_constants.items() if "TEMPLATE" in key}
            or {str(path): _file_hash(path) for path in command_files}
        ),
        "leanaide_api_task": os.environ.get("LEANAIDE_API_TASK", "translate_def"),
        "leanaide_prompt_style": os.environ.get(
            "LEANAIDE_PROMPT_STYLE", "endpoint_specific_v2"
        ),
        "leanaide_prompt_variant": os.environ.get("LEANAIDE_PROMPT_VARIANT", "baseline"),
        "leanaide_normalization_version": "source-normalization-v1",
        "leanaide_renderer_version": "leanaide-minimal-v1",
        "leanaide_candidate_count": os.environ.get("LEANAIDE_NUM_CANDIDATES", "4"),
        "leanaide_temperature": os.environ.get("LEANAIDE_TEMPERATURE", "4"),
    }


def _generation_status(output: AgentOutput) -> str:
    stop_reason = str(output.metadata.get("stop_reason", "")).lower()
    if stop_reason in {"max_tokens", "length", "model_context_window_exceeded"}:
        return "truncated"
    if output.output.strip() and not output.error:
        return "success"
    error = output.error.lower()
    if is_authentication_error(error):
        return "authentication_failure"
    transient = (
        "http 429", "http 500", "http 502", "http 503", "http 504",
        "timed out", "timeout", "connection reset", "temporarily unavailable",
        "temporary failure", "remote end closed", "urlopen error",
        "leanaide http 502", "still starting",
    )
    return "retryable" if any(marker in error for marker in transient) else "permanent_failure"


def _retry_delays() -> list[float]:
    configured = os.environ.get("VCG_GENERATION_RETRY_DELAYS_SEC", "").strip()
    if configured:
        return [float(value) for value in configured.split(",") if value.strip()]
    return [5.0, 15.0, 45.0, 120.0, 300.0]


def _generate_with_retries(
    agent: SubprocessAgent,
    task: EvalTask,
    attempts_path: Path,
) -> tuple[AgentOutput, str, list[dict[str, Any]]]:
    history: list[dict[str, Any]] = []
    delays = _retry_delays()
    initial_budget = int(os.environ.get("OPENAI_MAX_OUTPUT_TOKENS", os.environ.get("CLAUDE_VERTEX_MAX_TOKENS", "4096")))
    ceiling = int(os.environ.get("OPENAI_MAX_OUTPUT_TOKENS_CEILING", os.environ.get("CLAUDE_VERTEX_MAX_TOKENS_CEILING", "16384")))
    budget = initial_budget
    for attempt in range(1, len(delays) + 2):
        attempt_task = replace(
            task.agent_task,
            generation_max_tokens=budget,
        )
        output = agent.run(attempt_task)
        status = _generation_status(output)
        http_match = re.search(r"\bHTTP\s+(\d{3})\b", output.error, re.IGNORECASE)
        entry = {
            "task_id": task.task_id,
            "attempt": attempt,
            "status": status,
            "error": output.error,
            "http_status": int(http_match.group(1)) if http_match else None,
            "latency_sec": output.latency_sec,
            "usage": output.metadata.get("usage"),
            "max_tokens": budget,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        if status in {"success", "permanent_failure", "authentication_failure"}:
            history.append(entry)
            _append_jsonl(attempts_path, entry)
            return output, status, history
        if attempt > len(delays):
            history.append(entry)
            _append_jsonl(attempts_path, entry)
            return output, status, history
        if status == "truncated":
            budget = min(ceiling, max(budget + 1, budget * 2))
        retry_after = output.metadata.get("retry_after_sec")
        if retry_after is None:
            match = re.search(r"retry_after_sec=([0-9.]+)", output.error)
            retry_after = match.group(1) if match else None
        try:
            delay = float(retry_after) if retry_after is not None else delays[attempt - 1]
        except (TypeError, ValueError):
            delay = delays[attempt - 1]
        jittered = delay * random.uniform(0.8, 1.2)
        entry["retry_delay_sec"] = round(jittered, 3)
        entry["cumulative_delay_sec"] = round(
            sum(float(item.get("retry_delay_sec", 0)) for item in history) + jittered,
            3,
        )
        history.append(entry)
        _append_jsonl(attempts_path, entry)
        time.sleep(jittered)
    raise AssertionError("unreachable")


def _manifest(
    *,
    tasks: list[EvalTask],
    agent: SubprocessAgent,
    dataset_root: Path | None,
    random_seed: int,
    max_cases: int | None,
    sample_cases: int | None,
    source_datasets: set[str] | None,
    timeout_sec: float,
    lean_workspace: Path | None,
    disable_beq: bool,
    disable_gted: bool,
    disable_leanscorer: bool,
    abort_on_auth_error: bool,
    typecheck_workers: int,
    beq_workers: int,
    gted_workers: int,
    gted_batch_size: int,
    metric_profile: str,
) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "engine": "lean-specgen-batch-v1",
        "dataset": {
            "root": str(dataset_root.resolve()) if dataset_root else None,
            "random_seed": random_seed,
            "max_cases": max_cases,
            "sample_cases": sample_cases,
            "source_datasets": sorted(source_datasets or ()),
            "task_ids": [task.task_id for task in tasks],
            "task_fingerprint": _stable_hash([task.to_json() for task in tasks]),
        },
        "agent": {
            "name": agent.name,
            "version": agent.version,
            "command": list(agent.command),
            "timeout_sec": agent.timeout_sec,
        },
        "metrics": {
            "timeout_sec": timeout_sec,
            "lean_workspace": str(lean_workspace.resolve()) if lean_workspace else None,
            "disable_beq": disable_beq,
            "disable_gted": disable_gted,
            "disable_leanscorer": disable_leanscorer,
            "abort_on_auth_error": abort_on_auth_error,
            "typecheck_workers": typecheck_workers,
            "beq_workers": beq_workers,
            "gted_workers": gted_workers,
            "gted_batch_size": gted_batch_size,
            "profile": metric_profile,
        },
    }


def _validate_or_create_manifest(checkpoint_dir: Path, expected: dict[str, Any]) -> None:
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    path = checkpoint_dir / "manifest.json"
    if path.is_file():
        actual = json.loads(path.read_text(encoding="utf-8"))
        if actual != expected:
            raise IncompatibleCheckpointError(
                f"incompatible checkpoint manifest at {path}; use a new --out-dir"
            )
        return
    existing = [entry for entry in checkpoint_dir.iterdir() if entry.name != "manifest.json"]
    if existing:
        raise IncompatibleCheckpointError(
            f"checkpoint files exist without a manifest in {checkpoint_dir}"
        )
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(expected, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def _record_to_output(record: dict[str, Any]) -> AgentOutput:
    metadata = record.get("metadata") if isinstance(record.get("metadata"), dict) else {}
    return AgentOutput(
        output=str(record.get("output", "")),
        raw_output=str(record.get("raw_output", "")),
        provider_response=record.get("provider_response"),
        metadata={
            **metadata,
            "generation_status": record.get("status", ""),
            "generation_attempts": len(record.get("attempt_history", [])),
            "generation_retry_count": max(0, len(record.get("attempt_history", [])) - 1),
            "generation_truncations": sum(
                attempt.get("status") == "truncated"
                for attempt in record.get("attempt_history", [])
                if isinstance(attempt, dict)
            ),
        },
        error=str(record.get("error", "")),
        latency_sec=float(record.get("latency_sec", 0.0)),
    )


def _checkpoint_metric(
    checkpoint_dir: Path,
    name: str,
    records: dict[str, dict[str, Any]],
) -> None:
    path = checkpoint_dir / f"{name}.jsonl"
    for task_id, record in records.items():
        _append_jsonl(path, {"task_id": task_id, **record})


def run_batched_lean_specgen(
    *,
    tasks: list[EvalTask],
    agent: SubprocessAgent,
    out_dir: Path,
    dataset_root: Path | None,
    random_seed: int,
    max_cases: int | None,
    sample_cases: int | None,
    source_datasets: set[str] | None,
    timeout_sec: float,
    lean_workspace: Path | None,
    disable_beq: bool,
    disable_gted: bool,
    disable_leanscorer: bool,
    abort_on_auth_error: bool,
    typecheck_workers: int,
    beq_workers: int,
    gted_workers: int,
    gted_batch_size: int,
    show_progress: bool,
    metric_groups: set[str] | None = None,
    generation_workers: int = 1,
    validation_workers: int = 4,
    metric_profile: str = "lean-specgen-full-v1",
    generation_only: bool = False,
    metrics_only: bool = False,
    generation_source: Path | None = None,
    allow_permanent_generation_failures: bool = False,
    refresh_generation_cache: bool = False,
) -> BenchmarkReport:
    for name, count in (("generation_workers", generation_workers), ("validation_workers", validation_workers), ("typecheck_workers", typecheck_workers), ("beq_workers", beq_workers), ("gted_workers", gted_workers)):
        if count < 1:
            raise ValueError(f"{name} must be positive")
    validate_profile(metric_profile)
    groups = {"typecheck", "fast", "verina", "beq", "gted", "leanscorer"} if metric_groups is None else set(metric_groups)
    if not groups or groups - {"typecheck", "fast", "verina", "beq", "gted", "leanscorer"}:
        raise ValueError("invalid metric_groups")
    disable_beq = disable_beq or "beq" not in groups
    disable_gted = disable_gted or "gted" not in groups
    disable_leanscorer = disable_leanscorer or "leanscorer" not in groups
    common_metrics_only = is_common_profile(metric_profile)
    include_verina = not common_metrics_only and "verina" in groups
    out_dir.mkdir(parents=True, exist_ok=True)
    expected_manifest = _manifest(
        tasks=tasks,
        agent=agent,
        dataset_root=dataset_root,
        random_seed=random_seed,
        max_cases=max_cases,
        sample_cases=sample_cases,
        source_datasets=source_datasets,
        timeout_sec=timeout_sec,
        lean_workspace=lean_workspace,
        disable_beq=disable_beq,
        disable_gted=disable_gted,
        disable_leanscorer=disable_leanscorer,
        abort_on_auth_error=abort_on_auth_error,
        typecheck_workers=typecheck_workers,
        beq_workers=beq_workers,
        gted_workers=gted_workers,
        gted_batch_size=gted_batch_size,
        metric_profile=metric_profile,
    )
    generation_identity = _generation_identity(agent)
    replay_rows = None
    if generation_source is not None:
        if not metrics_only or generation_only or refresh_generation_cache:
            raise ValueError("generation_source requires metrics-only without cache refresh")
        generation_source = generation_source.resolve()
        if generation_source == out_dir.resolve():
            raise ValueError("generation_source must differ from evaluation output")
        source_manifest = json.loads((generation_source / "generation-manifest.json").read_text())
        source_dataset = source_manifest["dataset"]
        for field in ("task_ids", "task_fingerprint", "random_seed", "sample_cases", "source_datasets"):
            if source_dataset.get(field) != expected_manifest["dataset"].get(field):
                raise ValueError(f"replay dataset mismatch: {field}")
        generation_identity = source_manifest["generation_identity"]
        if generation_identity.get("agent_name") != agent.name or generation_identity.get("agent_version") != agent.version:
            raise ValueError("replay agent name/version mismatch")
        replay_rows = _load_generation_cache(generation_source / "generations.jsonl", generation_identity)
        if set(replay_rows) != {task.task_id for task in tasks}:
            raise ValueError("replay requires exactly one saved successful generation per sampled task")
        for task in tasks:
            if replay_rows[task.task_id].get("task_fingerprint") != _stable_hash(task.to_json()):
                raise ValueError(f"replay task fingerprint mismatch: {task.task_id}")
        provenance = {
            "mode": "saved-generation-metrics-only",
            "source_directory": str(generation_source),
            "source_files_sha256": {name: _file_hash(generation_source / name) for name in
                ("generation-manifest.json", "generations.jsonl", "generation-attempts.jsonl", "generation-summary.json")},
            "source_generation_identity": generation_identity,
            "evaluation_platform": sys.platform,
            "evaluation_python": sys.executable,
            "imported_at": datetime.now(timezone.utc).isoformat(),
            "row_count": len(replay_rows),
        }
        (out_dir / "generation-replay-provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
        for row in replay_rows.values():
            row["metadata"] = {**row.get("metadata", {}), "generation_replay": provenance}
    generation_manifest = {
        "schema_version": 1,
        "dataset": expected_manifest["dataset"],
        "generation_identity": generation_identity,
    }
    generation_manifest_path = out_dir / "generation-manifest.json"
    if generation_manifest_path.is_file():
        actual_generation = json.loads(generation_manifest_path.read_text())
        if actual_generation != generation_manifest:
            _append_jsonl(
                out_dir / "generation-manifest-history.jsonl",
                {
                    "task_id": f"manifest:{datetime.now(timezone.utc).isoformat()}",
                    "superseded_manifest": actual_generation,
                },
            )
    if (
        not generation_manifest_path.is_file()
        or json.loads(generation_manifest_path.read_text()) != generation_manifest
    ):
        temporary = generation_manifest_path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(generation_manifest, indent=2, sort_keys=True) + "\n"
        )
        temporary.replace(generation_manifest_path)

    implementation_hashes = _METRIC_IMPLEMENTATION_HASHES
    metric_manifest = {
        "schema_version": 1,
        "dataset_fingerprint": expected_manifest["dataset"]["task_fingerprint"],
        "profile": metric_profile,
        "generation_identity_fingerprint": _stable_hash(generation_identity),
        "lean_workspace": expected_manifest["metrics"]["lean_workspace"],
        "evaluation_context_fingerprint": MATHLIB_CONTEXT_FINGERPRINT,
    }
    if metric_groups is not None:
        metric_manifest["metric_groups"] = sorted(groups)
    metric_key = _stable_hash(metric_manifest)[:16]
    checkpoint_dir = out_dir / ".checkpoints" / metric_key
    _validate_or_create_manifest(checkpoint_dir, metric_manifest)

    durable_generation_path = out_dir / "generations.jsonl"
    attempts_path = out_dir / "generation-attempts.jsonl"
    if refresh_generation_cache and not metrics_only:
        durable_generation_path.unlink(missing_ok=True)
        attempts_path.unlink(missing_ok=True)
        shutil.rmtree(out_dir / ".checkpoints", ignore_errors=True)
    generated = replay_rows if replay_rows is not None else _load_generation_cache(durable_generation_path, generation_identity)
    attempts = _load_jsonl(attempts_path)
    generation_bar = tqdm(
        total=len(tasks),
        initial=sum(task.task_id in generated for task in tasks),
        desc=f"Generation ({agent.name})",
        unit="example",
        disable=not show_progress,
    )
    def generate_task(task: EvalTask) -> None:
        if task.task_id in generated:
            if (
                generated[task.task_id].get("status") == "permanent_failure"
                and not allow_permanent_generation_failures
            ):
                raise RuntimeError(
                    f"{agent.name} has a cached permanent generation failure for "
                    f"{task.task_id}; pass the explicit override to continue"
                )
            return
        if metrics_only:
            failure = attempts.get(task.task_id, {})
            generated[task.task_id] = {
                "task_id": task.task_id,
                "task_fingerprint": _stable_hash(task.to_json()),
                "generation_identity": generation_identity,
                "status": "permanent_failure",
                "attempt_history": [failure] if failure else [],
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "output": "",
                "raw_output": "",
                "provider_response": None,
                "metadata": {"generation_status": "permanent_failure", "missing_cache": True},
                "error": str(failure.get("error", "missing successful generation cache")),
                "latency_sec": 0.0,
            }
            return
        output, status, attempt_history = _generate_with_retries(
            agent, task, attempts_path
        )
        if status == "authentication_failure":
            raise AuthenticationError(
                f"{agent.name} authentication failed on task {task.task_id}; "
                f"aborting before metric computation: {output.error}"
            )
        if status == "retryable" or status == "truncated":
            raise RuntimeError(
                f"{agent.name} exhausted retries for {task.task_id}: "
                f"{output.error or status}"
            )
        row = {
            "task_id": task.task_id,
            "task_fingerprint": _stable_hash(task.to_json()),
            "generation_identity": generation_identity,
            "status": status,
            "attempt_history": attempt_history,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            **asdict(output),
        }
        if status == "success":
            _append_jsonl(durable_generation_path, row)
            generation_bar.update(1)
        # Keep failures available to the current invocation when explicitly
        # allowed, but never make them durable cache hits.
        generated[task.task_id] = row
        if status == "permanent_failure" and not allow_permanent_generation_failures:
            raise RuntimeError(
                f"{agent.name} permanent generation failure for {task.task_id}: "
                f"{output.error}; it will be retried on the next run"
            )
    # Submit only one task per worker; drain in-flight work on failure so its
    # successful output remains checkpointed, but do not start additional calls.
    remaining = iter(tasks)
    try:
        with ThreadPoolExecutor(max_workers=generation_workers) as pool:
            pending_generation = set()
            for _ in range(generation_workers):
                task = next(remaining, None)
                if task is not None:
                    pending_generation.add(pool.submit(generate_task, task))
            while pending_generation:
                done, pending_generation = wait(pending_generation, return_when=FIRST_COMPLETED)
                for future in done:
                    future.result()
                for _ in done:
                    task = next(remaining, None)
                    if task is not None:
                        pending_generation.add(pool.submit(generate_task, task))
    finally:
        generation_bar.close()
    if generation_only:
        summary = {
            "generation_only": True,
            "agent": generation_identity,
            "row_count": len(generated),
            "expected_row_count": len(tasks),
            "successful": sum(row.get("status") == "success" for row in generated.values()),
            "permanent_failures": sum(
                row.get("status") == "permanent_failure" for row in generated.values()
            ),
        }
        (out_dir / "generation-summary.json").write_text(
            json.dumps(summary, indent=2, sort_keys=True) + "\n"
        )
        return BenchmarkReport(results=[], summary=summary, run_dir=out_dir)

    items = [
        BatchMetricItem(task=task, output=_record_to_output(generated[task.task_id]))
        for task in tasks
    ]
    metric_fingerprints = {
        "typecheck": _stable_hash([implementation_hashes["typecheck"], MATHLIB_CONTEXT_FINGERPRINT])[:12],
        "fast": _stable_hash([implementation_hashes["fast"], metric_profile])[:12],
        "beq": _stable_hash([implementation_hashes["beq"], disable_beq])[:12],
        "gted": _stable_hash([implementation_hashes["gted"], disable_gted])[:12],
        "leanscorer": _stable_hash([implementation_hashes["leanscorer"], disable_leanscorer])[:12],
    }
    metric_paths = {
        name: checkpoint_dir / f"{name}-{fingerprint}.jsonl"
        for name, fingerprint in metric_fingerprints.items()
    }
    typecheck_path = metric_paths["typecheck"]
    fast_path = metric_paths["fast"]
    beq_path = metric_paths["beq"]
    gted_path = metric_paths["gted"]
    leanscorer_path = metric_paths["leanscorer"]
    typecheck = _load_jsonl(typecheck_path)
    fast = _load_jsonl(fast_path)
    beq = _load_jsonl(beq_path)
    gted = _load_jsonl(gted_path)
    leanscorer = _load_jsonl(leanscorer_path)
    checkpoint_lock = threading.Lock()

    pending = {"value": None, "detail": _detail_placeholder("pending_metric_phase")}
    pending_fast_names = [
        "normalized_exact_match", "signature_f1", "logical_atom_f1",
    ]
    if not common_metrics_only:
        pending_fast_names.extend(
            [
                "positive_test_recall", "negative_test_rejection",
                "behavioral_balanced_accuracy", "soundness_status",
                "completeness_status", "verina_pass_at_1",
            ]
        )
    pending_fast = {
        "value": {name: None for name in pending_fast_names},
        "detail": {
            name: _detail_placeholder("pending_metric_phase")
            for name in pending_fast_names
        },
    }

    def build_results(completed_phase: str) -> list[BenchmarkResult]:
        """Assemble a dashboard-safe snapshot, including pending metric phases."""
        snapshot: list[BenchmarkResult] = []
        for item in items:
            task_id = item.task.task_id
            metrics = assemble_lean_metrics(
                item,
                typecheck.get(task_id, pending),
                beq.get(task_id, pending),
                gted.get(task_id, pending),
                leanscorer.get(task_id, pending),
                fast=fast.get(task_id, pending_fast),
                lean_workspace=lean_workspace,
                timeout_sec=timeout_sec,
                common_metrics_only=common_metrics_only,
            )
            snapshot.append(
                BenchmarkResult(
                    task_id=task_id,
                    stage=item.task.stage,
                    backend=item.task.backend,
                    language=item.task.language,
                    source_dataset=item.task.source_dataset,
                    source_split=item.task.source_split,
                    source_id=item.task.source_id,
                    task_family_id=item.task.task_family_id,
                    prediction=item.output.output,
                    reference=item.task.reference,
                    metrics=metrics,
                    agent={
                        "name": agent.name,
                        "version": agent.version,
                        "metric_profile": metric_profile,
                        "metric_report_phase": completed_phase,
                        "generation_identity": generation_identity,
                        "generation_identity_fingerprint": _stable_hash(generation_identity),
                        "evaluation_context": "import Mathlib",
                        "evaluation_context_fingerprint": MATHLIB_CONTEXT_FINGERPRINT,
                        "metric_manifest_fingerprint": _stable_hash(metric_manifest),
                        "metric_fingerprints": metric_fingerprints,
                        **item.output.metadata,
                    },
                    raw_output=item.output.raw_output,
                    provider_response=item.output.provider_response,
                    error=item.output.error,
                    latency_sec=item.output.latency_sec,
                )
            )
        return snapshot

    def publish_results(completed_phase: str) -> None:
        write_reports(build_results(completed_phase), out_dir)

    def persist_metric(name: str):
        path = metric_paths[name]

        def persist(task_id: str, record: dict[str, Any]) -> None:
            with checkpoint_lock:
                _append_jsonl(path, {"task_id": task_id, **record})

        return persist

    if "typecheck" not in groups:
        typecheck = {item.task.task_id: {"value": None, "detail": _detail_placeholder("disabled_by_configuration")} for item in items}
    missing = [] if "typecheck" not in groups else [
        item for item in items
        if item.task.task_id not in typecheck
        or typecheck[item.task.task_id].get("value") is None
    ]
    if missing:
        bar = tqdm(total=len(missing), desc="Typecheck", unit="example", disable=not show_progress)
        try:
            persist = persist_metric("typecheck")
            new = evaluate_typecheck_batch(
                missing, workers=typecheck_workers,
                timeout_sec=_metric_timeout("VCG_LEAN_TYPECHECK_TIMEOUT_SEC", timeout_sec, 60),
                lean_workspace=lean_workspace,
                completed=lambda task_id, record: (persist(task_id, record), bar.update(1)),
            )
        finally:
            bar.close()
        persisted_ids = set(_load_jsonl(typecheck_path))
        for task_id, record in new.items():
            if task_id not in persisted_ids:
                persist_metric("typecheck")(task_id, record)
        typecheck.update({task_id: {"task_id": task_id, **record} for task_id, record in new.items()})
    publish_results("typecheck")

    missing = []
    if not groups.intersection({"fast", "verina"}):
        fast = {item.task.task_id: {"value": {}, "detail": {}} for item in items}
    for item in items:
        record = fast.get(item.task.task_id)
        if record is None or not isinstance(record.get("value"), dict):
            missing.append(item)
            continue
        requires_verina = include_verina and isinstance(item.task.metadata.get("signature"), dict) and isinstance(
            item.task.metadata.get("tests"), dict
        )
        if requires_verina and record["value"].get("verina_pass_at_1") is None:
            missing.append(item)
    if missing:
        bar = tqdm(total=len(missing), desc="Fast/VERINA metrics", unit="example", disable=not show_progress)
        try:
            persist = persist_metric("fast")
            new = evaluate_fast_batch(
                missing, workers=validation_workers, timeout_sec=timeout_sec,
                lean_workspace=lean_workspace, include_verina=include_verina,
                completed=lambda task_id, record: (persist(task_id, record), bar.update(1)),
            )
        finally:
            bar.close()
        persisted_ids = set(_load_jsonl(fast_path))
        for task_id, record in new.items():
            if task_id not in persisted_ids:
                persist_metric("fast")(task_id, record)
        fast.update({task_id: {"task_id": task_id, **record} for task_id, record in new.items()})
    publish_results("fast_verina")

    if disable_beq:
        beq = {
            item.task.task_id: {
                "value": None,
                "detail": _detail_placeholder("disabled_by_configuration"),
            }
            for item in items
        }
    missing = [] if disable_beq else [
        item for item in items
        if item.task.task_id not in beq or beq[item.task.task_id].get("value") is None
    ]
    if missing:
        bar = tqdm(total=len(missing), desc="BEq+", unit="example", disable=not show_progress)
        try:
            persist = persist_metric("beq")
            new = evaluate_beq_batch(
                missing, workers=beq_workers,
                timeout_sec=_metric_timeout("VCG_LEAN_BEQ_TIMEOUT_SEC", timeout_sec, 180),
                lean_workspace=lean_workspace,
                completed=lambda task_id, record: (persist(task_id, record), bar.update(1)),
            )
        finally:
            bar.close()
        persisted_ids = set(_load_jsonl(beq_path))
        for task_id, record in new.items():
            if task_id not in persisted_ids:
                persist_metric("beq")(task_id, record)
        beq.update({task_id: {"task_id": task_id, **record} for task_id, record in new.items()})
    publish_results("beq")

    if disable_gted:
        gted = {
            item.task.task_id: {
                "value": None,
                "detail": _detail_placeholder("disabled_by_configuration"),
            }
            for item in items
        }
    missing = [] if disable_gted else [
        item for item in items
        if item.task.task_id not in gted or gted[item.task.task_id].get("value") is None
    ]
    if missing:
        gted_bar = tqdm(
            total=len(missing),
            desc="GTED batches",
            unit="example",
            disable=not show_progress,
        )
        try:
            new = evaluate_gted_batch(
                missing,
                batch_size=gted_batch_size,
                workers=gted_workers,
                timeout_sec=_metric_timeout("VCG_LEAN_GTED_TIMEOUT_SEC", timeout_sec, 300),
                progress=gted_bar.update,
                completed=persist_metric("gted"),
            )
        finally:
            gted_bar.close()
        persisted_ids = set(_load_jsonl(gted_path))
        for task_id, record in new.items():
            if task_id not in persisted_ids:
                persist_metric("gted")(task_id, record)
        gted.update({task_id: {"task_id": task_id, **record} for task_id, record in new.items()})
    publish_results("gted")

    missing = [] if common_metrics_only or disable_leanscorer else [
        item for item in items
        if item.task.task_id not in leanscorer
        or (not disable_leanscorer and leanscorer[item.task.task_id].get("value") is None)
    ]
    if missing:
        if show_progress:
            status = "disabled" if disable_leanscorer else "evaluating"
            tqdm.write(f"LeanScorer: {status} for {len(missing)} missing row(s)")
        new = evaluate_leanscorer_batch(
            missing,
            disabled=disable_leanscorer,
            timeout_sec=_metric_timeout(
                "VCG_LEANSCORER_TOTAL_TIMEOUT_SEC", timeout_sec, 300
            ),
        )
        for task_id, record in new.items():
            _append_jsonl(leanscorer_path, {"task_id": task_id, **record})
        leanscorer.update(
            {task_id: {"task_id": task_id, **record} for task_id, record in new.items()}
        )
    if common_metrics_only or disable_leanscorer:
        leanscorer = {
            item.task.task_id: {
                "value": None,
                "detail": _detail_placeholder("not_needed_for_this_experiment" if disable_leanscorer else "excluded_by_metric_profile"),
            }
            for item in items
        }
    publish_results("leanscorer" if not common_metrics_only else "complete")

    for item in items:
        task_id = item.task.task_id
        _warn_unavailable_metrics(
            task_id,
            typecheck=typecheck[task_id],
            fast=fast[task_id],
            beq=beq[task_id],
            gted=gted[task_id],
            leanscorer=leanscorer[task_id],
        )

    results = build_results("complete")
    for path in metric_paths.values():
        if path.is_file():
            _compact_jsonl(path)
    return write_reports(results, out_dir)
