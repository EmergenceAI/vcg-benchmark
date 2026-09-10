"""Benchmark execution and report writing.

This module owns the end-to-end run loop: load tasks, invoke the black-box
agent, compute metrics, and persist row-level plus aggregate reports.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from time import perf_counter
from typing import Any
from tqdm import tqdm

from .agents import SubprocessAgent
from .datasets import load_tasks
from .lean_session import with_lean_sessions
from .metrics import compute_metrics, metric_catalog_json, metric_names
from .metrics.lean.profiles import COMMON_METRICS, LEAN_SPECGEN_COMMON_PROFILE


class AuthenticationError(RuntimeError):
    """Raised when an agent can no longer authenticate with its provider."""


def is_authentication_error(message: str) -> bool:
    """Recognize non-recoverable cloud authentication failures."""
    normalized = message.lower()
    indicators = (
        "gcloud.auth.print-access-token",
        "reauthentication failed",
        "gcloud auth login",
        "invalid authentication credentials",
        "invalid_grant",
        "access token has expired",
        "expired access token",
        "vertex http 401",
        "http 401: unauthenticated",
    )
    return any(indicator in normalized for indicator in indicators)


@dataclass(frozen=True)
class BenchmarkResult:
    """One benchmark result row."""

    task_id: str
    backend: str
    language: str
    source_dataset: str
    source_split: str
    source_id: str
    task_family_id: str
    prediction: str
    reference: str
    metrics: dict[str, Any]
    agent: dict[str, Any]
    raw_output: str = ""
    provider_response: dict[str, Any] | list[Any] | None = None
    stage: str = "specgen"
    error: str = ""
    latency_sec: float = 0.0

    def to_json(self) -> dict[str, Any]:
        """Return a JSON-serializable row."""
        return asdict(self)


@dataclass(frozen=True)
class BenchmarkReport:
    """Completed benchmark report handle."""

    results: list[BenchmarkResult]
    summary: dict[str, Any]
    run_dir: Path


def _aggregate(values: list[Any]) -> Any:
    """Aggregate booleans and numeric metrics while ignoring unavailable rows."""
    clean = [v for v in values if v is not None]
    if not clean:
        return None
    if all(isinstance(v, bool) for v in clean):
        return round(sum(1 for v in clean if v) / len(clean), 4)
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in clean):
        return round(sum(float(v) for v in clean) / len(clean), 4)
    return None


def _aggregate_signal_coverage(values: list[Any]) -> dict[str, Any]:
    """Aggregate Signal-Coverage cells using the paper's TC/SF definitions."""
    cells = ("TS", "TO", "SO", "BF")
    counts = {cell: sum(1 for value in values if value == cell) for cell in cells}
    unavailable = sum(1 for value in values if value not in cells)
    classified = sum(counts.values())
    return {
        "counts": {**counts, "unavailable": unavailable},
        "classified": classified,
        "total": len(values),
        "coverage": round(classified / len(values), 4) if values else 0.0,
        "tc": round((counts["TS"] + counts["SO"]) / classified, 4) if classified else None,
        "sf": round(counts["TS"] / classified, 4) if classified else None,
    }


def _aggregate_status(values: list[Any]) -> dict[str, int]:
    """Count bounded semantic-check outcomes without dropping categorical data."""
    labels = ("proved", "refuted", "unknown", "unavailable")
    return {label: sum(1 for value in values if value == label) for label in labels}


def summarize_results(results: list[BenchmarkResult]) -> dict[str, Any]:
    """Summarize results by agent and source dataset."""
    groups: dict[str, dict[str, Any]] = {}
    for result in results:
        agent = result.agent
        # Grouping by backend and source dataset keeps mixed Dafny/Lean runs and
        # mixed source corpora from being averaged into one misleading number.
        key = "|".join(
            [result.backend, agent.get("name", ""), agent.get("version", ""), result.source_dataset]
        )
        group = groups.setdefault(
            key,
            {
                "key": key,
                "agent": agent,
                "backend": result.backend,
                "language": result.language,
                "source_dataset": result.source_dataset,
                "count": 0,
                "errors": 0,
                "metrics": {},
                "generation": {
                    "successful": 0,
                    "permanent_failures": 0,
                    "retries": 0,
                    "truncations": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                },
            },
        )
        group["count"] += 1
        if result.error:
            group["errors"] += 1
        generation = group["generation"]
        status = str(agent.get("generation_status", "success" if not result.error else ""))
        generation["successful"] += status == "success"
        generation["permanent_failures"] += status == "permanent_failure"
        generation["retries"] += int(agent.get("generation_retry_count", 0) or 0)
        generation["truncations"] += int(agent.get("generation_truncations", 0) or 0)
        usage = agent.get("usage")
        if isinstance(usage, dict):
            generation["input_tokens"] += int(
                usage.get("input_tokens", usage.get("prompt_tokens", 0)) or 0
            )
            generation["output_tokens"] += int(
                usage.get("output_tokens", usage.get("completion_tokens", 0)) or 0
            )
        for name, value in result.metrics.items():
            if isinstance(value, dict):
                continue
            group["metrics"].setdefault(name, []).append(value)
    for group in groups.values():
        raw_metrics = group["metrics"]
        group["metric_denominators"] = {
            name: {
                "available": sum(value is not None and value != "unavailable" for value in values),
                "unavailable": sum(value is None or value == "unavailable" for value in values),
                "total": len(values),
            }
            for name, values in raw_metrics.items()
        }
        group["metrics"] = {
            name: (
                _aggregate_signal_coverage(values)
                if name == "signal_coverage_cell"
                else _aggregate_status(values)
                if name in {"soundness_status", "completeness_status"}
                else _aggregate(values)
            )
            for name, values in raw_metrics.items()
            if (
                name == "signal_coverage_cell"
                or name in {"soundness_status", "completeness_status"}
                or _aggregate(values) is not None
            )
        }
        input_rate = float(os.environ.get("VCG_VERTEX_INPUT_USD_PER_MILLION", "0"))
        output_rate = float(os.environ.get("VCG_VERTEX_OUTPUT_USD_PER_MILLION", "0"))
        generation = group["generation"]
        generation["estimated_cost_usd"] = (
            round(
                generation["input_tokens"] * input_rate / 1_000_000
                + generation["output_tokens"] * output_rate / 1_000_000,
                4,
            )
            if input_rate or output_rate
            else None
        )
    common_profile = bool(results) and all(
        result.agent.get("metric_profile") == LEAN_SPECGEN_COMMON_PROFILE
        for result in results
        if result.backend == "lean" and result.stage == "specgen"
    )
    catalogs = {
        (backend if stage == "specgen" else f"{backend}:{stage}"): metric_catalog_json(
            backend, stage
        )
        for backend, stage in sorted({(result.backend, result.stage) for result in results})
    }
    if common_profile and "lean" in catalogs:
        catalogs["lean"] = [
            definition
            for definition in catalogs["lean"]
            if definition.get("name") in COMMON_METRICS
        ]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "row_count": len(results),
        "metric_profile": (
            LEAN_SPECGEN_COMMON_PROFILE if common_profile else "mixed-or-default"
        ),
        "groups": list(groups.values()),
        "metric_catalog": catalogs,
    }


def summary_markdown(summary: dict[str, Any]) -> str:
    """Render a compact Markdown summary."""
    lines = [
        "# VCG Benchmark Summary",
        "",
        f"Rows: {summary.get('row_count', 0)}",
        "",
        "| Group | Rows | Errors | Key metrics |",
        "| --- | ---: | ---: | --- |",
    ]
    preferred = [
        "proof_valid",
        "pass_at_1",
        "no_proof_placeholders",
        "proof_token_count",
        "proof_token_ratio",
        "proof_token_reduction",
        "typecheck_ok",
        "normalized_exact_match",
        "signature_f1",
        "logical_atom_f1",
        "behavioral_balanced_accuracy",
        "verina_pass_at_1",
        "verify_ok",
        "equivalence_score",
        "beq",
        "gted",
        "leanscorer",
        "signal_coverage_cell",
    ]
    for group in summary.get("groups", []):
        metrics = group.get("metrics", {})
        shown = ", ".join(f"{name}={metrics[name]}" for name in preferred if name in metrics)
        lines.append(
            f"| `{group.get('key', '')}` | {group.get('count', 0)} | "
            f"{group.get('errors', 0)} | {shown or '-'} |"
        )
    lines.append("")
    return "\n".join(lines)


def write_reports(results: list[BenchmarkResult], out_dir: Path) -> BenchmarkReport:
    """Write result rows and summaries.

    `results.jsonl` is the durable row-level artifact; the JSON and Markdown
    summaries are derived views for quick inspection.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.jsonl"
    temporary_results = results_path.with_suffix(".jsonl.tmp")
    with temporary_results.open("w", encoding="utf-8") as f:
        for result in results:
            f.write(json.dumps(result.to_json(), sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())
    temporary_results.replace(results_path)
    summary = summarize_results(results)
    summary_path = out_dir / "summary.json"
    temporary_summary = summary_path.with_suffix(".json.tmp")
    temporary_summary.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    temporary_summary.replace(summary_path)
    markdown_path = out_dir / "summary.md"
    temporary_markdown = markdown_path.with_suffix(".md.tmp")
    temporary_markdown.write_text(summary_markdown(summary), encoding="utf-8")
    temporary_markdown.replace(markdown_path)
    return BenchmarkReport(results=results, summary=summary, run_dir=out_dir)


@with_lean_sessions
def run_benchmark(
    *,
    agent: SubprocessAgent,
    out_dir: Path,
    dataset_root: Path | None = None,
    backend: str = "dafny",
    stage: str = "specgen",
    max_cases: int | None = None,
    sample_cases: int | None = None,
    random_seed: int = 0,
    source_datasets: set[str] | None = None,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
    lean_beq_command: str | None = None,
    lean_gted_command: str | None = None,
    lean_leanscorer_command: str | None = None,
    disable_beq: bool = False,
    disable_gted: bool = False,
    disable_leanscorer: bool = False,
    abort_on_auth_error: bool = False,
    legacy_sequential: bool = False,
    metric_groups: set[str] | None = None,
    generation_workers: int = 1,
    validation_workers: int = 4,
    typecheck_workers: int = 1,
    beq_workers: int = 1,
    gted_workers: int = 1,
    gted_batch_size: int = 32,
    show_progress: bool = False,
    metric_profile: str = "lean-specgen-full-v1",
    generation_only: bool = False,
    metrics_only: bool = False,
    generation_source: Path | None = None,
    allow_permanent_generation_failures: bool = False,
    refresh_generation_cache: bool = False,
) -> BenchmarkReport:
    """Run the SpecGen benchmark for a black-box subprocess agent."""
    results: list[BenchmarkResult] = []
    tasks = load_tasks(
        dataset_root,
        backend=backend,
        stage=stage,
        max_cases=max_cases,
        sample_cases=sample_cases,
        random_seed=random_seed,
        source_datasets=source_datasets,
    )
    use_batch_engine = (
        backend == "lean"
        and stage == "specgen"
        and not legacy_sequential
        and not any((lean_beq_command, lean_gted_command, lean_leanscorer_command))
    )
    if generation_source is not None and (not metrics_only or not use_batch_engine):
        raise ValueError("generation_source requires the batched Lean SpecGen metrics-only engine")
    if use_batch_engine:
        from .batch_runner import run_batched_lean_specgen

        return run_batched_lean_specgen(
            tasks=tasks,
            agent=agent,
            out_dir=out_dir,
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
            metric_groups=metric_groups,
            generation_workers=generation_workers,
            validation_workers=validation_workers,
            typecheck_workers=typecheck_workers,
            beq_workers=beq_workers,
            gted_workers=gted_workers,
            gted_batch_size=gted_batch_size,
            show_progress=show_progress,
            metric_profile=metric_profile,
            generation_only=generation_only,
            metrics_only=metrics_only,
            generation_source=generation_source,
            allow_permanent_generation_failures=allow_permanent_generation_failures,
            refresh_generation_cache=refresh_generation_cache,
        )
    example_bar = tqdm(
        total=len(tasks),
        desc=f"Examples ({agent.name})",
        unit="example",
        position=0,
        disable=not show_progress,
    )
    for example_index, task in enumerate(tasks, start=1):
        # Keep the agent call and metric computation separate in the result row:
        # an agent may fail while metrics can still record parser/tool signals
        # for the empty or partial prediction.
        example_bar.set_description(f"Examples ({agent.name}) {example_index}/{len(tasks)}")
        example_bar.set_postfix_str("stage=agent generation")
        example_bar.refresh()
        agent_started_at = perf_counter()
        output = agent.run(task.agent_task)
        agent_elapsed = perf_counter() - agent_started_at
        if abort_on_auth_error and output.error and is_authentication_error(output.error):
            example_bar.close()
            raise AuthenticationError(
                f"{agent.name} authentication failed on task {task.task_id}; "
                f"aborting before metric computation: {output.error}"
            )
        example_bar.set_postfix_str(f"stage=metrics · agent={agent_elapsed:.1f}s")
        example_bar.refresh()
        metric_bar = tqdm(
            total=len(metric_names(backend, stage)),
            desc=f"Metrics {example_index}/{len(tasks)}",
            unit="metric",
            position=1,
            leave=True,
            disable=not show_progress,
        )
        metric_started_at: dict[str, float] = {}
        metric_timings: dict[str, float] = {}

        def metric_progress(
            event: str, name: str, value: Any, completed: int, total: int
        ) -> None:
            if event == "start":
                metric_started_at[name] = perf_counter()
                metric_bar.set_description(
                    f"Metrics {example_index}/{len(tasks)} · evaluating {name}"
                )
            else:
                finished_at = perf_counter()
                started_at = metric_started_at.pop(name, finished_at)
                elapsed = finished_at - started_at
                metric_timings[name] = elapsed
                metric_bar.set_postfix_str(
                    f"last={name}={value} · {elapsed:.1f}s"
                )
                metric_bar.update(max(0, completed - metric_bar.n))

        metrics = compute_metrics(
            task,
            output,
            timeout_sec=timeout_sec,
            lean_workspace=lean_workspace,
            lean_beq_command=lean_beq_command,
            lean_gted_command=lean_gted_command,
            lean_leanscorer_command=lean_leanscorer_command,
            disable_leanscorer=disable_leanscorer,
            progress=metric_progress if show_progress and backend == "lean" else None,
        )
        if backend != "lean":
            metric_bar.update(metric_bar.total)
        metric_bar.set_description(f"Metrics {example_index}/{len(tasks)} · complete")
        metric_bar.close()
        if show_progress and metric_timings:
            tqdm.write(
                f"Timing {example_index}/{len(tasks)}: agent={agent_elapsed:.1f}s; "
                + ", ".join(
                    f"{name}={seconds:.1f}s" for name, seconds in metric_timings.items()
                )
            )
        results.append(
            BenchmarkResult(
                task_id=task.task_id,
                stage=task.stage,
                backend=task.backend,
                language=task.language,
                source_dataset=task.source_dataset,
                source_split=task.source_split,
                source_id=task.source_id,
                task_family_id=task.task_family_id,
                prediction=output.output,
                reference=task.reference,
                metrics=metrics,
                agent={"name": agent.name, "version": agent.version, **output.metadata},
                raw_output=output.raw_output,
                provider_response=output.provider_response,
                error=output.error,
                latency_sec=output.latency_sec,
            )
        )
        example_bar.set_postfix_str(f"last={task.task_id}")
        example_bar.update(1)
    example_bar.close()
    return write_reports(results, out_dir)
