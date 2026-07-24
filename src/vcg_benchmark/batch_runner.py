"""Two-phase checkpointed runner for Lean SpecGen."""

from __future__ import annotations

from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
from typing import Any

from tqdm import tqdm

from .agents import AgentOutput, SubprocessAgent
from .batch_metrics import (
    BatchMetricItem,
    assemble_lean_metrics,
    evaluate_beq_batch,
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
from .tasks import SpecGenTask


class IncompatibleCheckpointError(RuntimeError):
    """Existing checkpoint state belongs to a different benchmark run."""


def _stable_hash(value: Any) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def _load_jsonl(path: Path) -> dict[str, dict[str, Any]]:
    if not path.is_file():
        return {}
    rows: dict[str, dict[str, Any]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        rows[str(row["task_id"])] = row
    return rows


def _append_jsonl(path: Path, row: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())


def _metric_timeout(env_name: str, requested: float, minimum: float) -> float:
    configured = os.environ.get(env_name, "").strip()
    return float(configured) if configured else max(requested, minimum)


def _manifest(
    *,
    tasks: list[SpecGenTask],
    agent: SubprocessAgent,
    dataset_root: Path | None,
    random_seed: int,
    max_cases: int | None,
    sample_cases: int | None,
    source_datasets: set[str] | None,
    timeout_sec: float,
    lean_workspace: Path | None,
    disable_leanscorer: bool,
    abort_on_auth_error: bool,
    typecheck_workers: int,
    beq_workers: int,
    gted_batch_size: int,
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
            "disable_leanscorer": disable_leanscorer,
            "abort_on_auth_error": abort_on_auth_error,
            "typecheck_workers": typecheck_workers,
            "beq_workers": beq_workers,
            "gted_batch_size": gted_batch_size,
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
    return AgentOutput(
        output=str(record.get("output", "")),
        raw_output=str(record.get("raw_output", "")),
        metadata=record.get("metadata") if isinstance(record.get("metadata"), dict) else {},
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
    tasks: list[SpecGenTask],
    agent: SubprocessAgent,
    out_dir: Path,
    dataset_root: Path | None,
    random_seed: int,
    max_cases: int | None,
    sample_cases: int | None,
    source_datasets: set[str] | None,
    timeout_sec: float,
    lean_workspace: Path | None,
    disable_leanscorer: bool,
    abort_on_auth_error: bool,
    typecheck_workers: int,
    beq_workers: int,
    gted_batch_size: int,
    show_progress: bool,
) -> BenchmarkReport:
    checkpoint_dir = out_dir / ".checkpoints"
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
        disable_leanscorer=disable_leanscorer,
        abort_on_auth_error=abort_on_auth_error,
        typecheck_workers=typecheck_workers,
        beq_workers=beq_workers,
        gted_batch_size=gted_batch_size,
    )
    _validate_or_create_manifest(checkpoint_dir, expected_manifest)

    generation_path = checkpoint_dir / "generation.jsonl"
    generated = _load_jsonl(generation_path)
    generation_bar = tqdm(
        total=len(tasks),
        initial=sum(task.task_id in generated for task in tasks),
        desc=f"Generation ({agent.name})",
        unit="example",
        disable=not show_progress,
    )
    for task in tasks:
        if task.task_id in generated:
            continue
        output = agent.run(task)
        if abort_on_auth_error and output.error and is_authentication_error(output.error):
            generation_bar.close()
            raise AuthenticationError(
                f"{agent.name} authentication failed on task {task.task_id}; "
                f"aborting before metric computation: {output.error}"
            )
        row = {
            "task_id": task.task_id,
            "task_fingerprint": _stable_hash(task.to_json()),
            **asdict(output),
        }
        _append_jsonl(generation_path, row)
        generated[task.task_id] = row
        generation_bar.update(1)
    generation_bar.close()

    items = [
        BatchMetricItem(task=task, output=_record_to_output(generated[task.task_id]))
        for task in tasks
    ]
    typecheck_path = checkpoint_dir / "typecheck.jsonl"
    beq_path = checkpoint_dir / "beq.jsonl"
    gted_path = checkpoint_dir / "gted.jsonl"
    leanscorer_path = checkpoint_dir / "leanscorer.jsonl"
    typecheck = _load_jsonl(typecheck_path)
    beq = _load_jsonl(beq_path)
    gted = _load_jsonl(gted_path)
    leanscorer = _load_jsonl(leanscorer_path)

    missing = [item for item in items if item.task.task_id not in typecheck]
    if missing:
        if show_progress:
            tqdm.write(f"Typecheck: evaluating {len(missing)} missing row(s)")
        new = evaluate_typecheck_batch(
            missing,
            workers=typecheck_workers,
            timeout_sec=_metric_timeout("VCG_LEAN_TYPECHECK_TIMEOUT_SEC", timeout_sec, 60),
            lean_workspace=lean_workspace,
        )
        _checkpoint_metric(checkpoint_dir, "typecheck", new)
        typecheck.update({task_id: {"task_id": task_id, **record} for task_id, record in new.items()})

    missing = [item for item in items if item.task.task_id not in beq]
    if missing:
        if show_progress:
            tqdm.write(f"BEq+: evaluating {len(missing)} missing row(s)")
        new = evaluate_beq_batch(
            missing,
            workers=beq_workers,
            timeout_sec=_metric_timeout("VCG_LEAN_BEQ_TIMEOUT_SEC", timeout_sec, 180),
            lean_workspace=lean_workspace,
        )
        _checkpoint_metric(checkpoint_dir, "beq", new)
        beq.update({task_id: {"task_id": task_id, **record} for task_id, record in new.items()})

    missing = [item for item in items if item.task.task_id not in gted]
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
                timeout_sec=_metric_timeout("VCG_LEAN_GTED_TIMEOUT_SEC", timeout_sec, 300),
                progress=gted_bar.update,
            )
        finally:
            gted_bar.close()
        _checkpoint_metric(checkpoint_dir, "gted", new)
        gted.update({task_id: {"task_id": task_id, **record} for task_id, record in new.items()})

    missing = [item for item in items if item.task.task_id not in leanscorer]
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
        _checkpoint_metric(checkpoint_dir, "leanscorer", new)
        leanscorer.update(
            {task_id: {"task_id": task_id, **record} for task_id, record in new.items()}
        )

    results: list[BenchmarkResult] = []
    for item in items:
        task_id = item.task.task_id
        metrics = assemble_lean_metrics(
            item,
            typecheck[task_id],
            beq[task_id],
            gted[task_id],
            leanscorer[task_id],
        )
        results.append(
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
                    **item.output.metadata,
                },
                error=item.output.error,
                latency_sec=item.output.latency_sec,
            )
        )
    return write_reports(results, out_dir)
