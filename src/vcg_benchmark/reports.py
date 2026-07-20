"""Benchmark execution and report writing.

This module owns the end-to-end run loop: load tasks, invoke the black-box
agent, compute metrics, and persist row-level plus aggregate reports.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from .agents import SubprocessAgent
from .datasets import load_tasks
from .metrics import compute_metrics, metric_catalog_json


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
            },
        )
        group["count"] += 1
        if result.error:
            group["errors"] += 1
        for name, value in result.metrics.items():
            if isinstance(value, dict):
                continue
            group["metrics"].setdefault(name, []).append(value)
    for group in groups.values():
        group["metrics"] = {
            name: aggregate
            for name, values in group["metrics"].items()
            if (aggregate := _aggregate(values)) is not None
        }
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "row_count": len(results),
        "groups": list(groups.values()),
        "metric_catalog": {
            (backend if stage == "specgen" else f"{backend}:{stage}"): metric_catalog_json(
                backend, stage
            )
            for backend, stage in sorted({(result.backend, result.stage) for result in results})
        },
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
    with (out_dir / "results.jsonl").open("w", encoding="utf-8") as f:
        for result in results:
            f.write(json.dumps(result.to_json(), sort_keys=True) + "\n")
    summary = summarize_results(results)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out_dir / "summary.md").write_text(summary_markdown(summary), encoding="utf-8")
    return BenchmarkReport(results=results, summary=summary, run_dir=out_dir)


def run_benchmark(
    *,
    agent: SubprocessAgent,
    out_dir: Path,
    dataset_root: Path | None = None,
    backend: str = "dafny",
    stage: str = "specgen",
    max_cases: int | None = None,
    source_datasets: set[str] | None = None,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
    lean_beq_command: str | None = None,
    lean_gted_command: str | None = None,
    lean_leanscorer_command: str | None = None,
) -> BenchmarkReport:
    """Run the SpecGen benchmark for a black-box subprocess agent."""
    results: list[BenchmarkResult] = []
    for task in load_tasks(
        dataset_root,
        backend=backend,
        stage=stage,
        max_cases=max_cases,
        source_datasets=source_datasets,
    ):
        # Keep the agent call and metric computation separate in the result row:
        # an agent may fail while metrics can still record parser/tool signals
        # for the empty or partial prediction.
        output = agent.run(task)
        metrics = compute_metrics(
            task,
            output,
            timeout_sec=timeout_sec,
            lean_workspace=lean_workspace,
            lean_beq_command=lean_beq_command,
            lean_gted_command=lean_gted_command,
            lean_leanscorer_command=lean_leanscorer_command,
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
                error=output.error,
                latency_sec=output.latency_sec,
            )
        )
    return write_reports(results, out_dir)
