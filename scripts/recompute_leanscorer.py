#!/usr/bin/env python3
"""Refresh only LeanScorer in existing Lean benchmark result directories."""

from __future__ import annotations

import argparse
from dataclasses import replace
import json
import os
from pathlib import Path
from typing import Any

from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.metrics.lean.adapters.mathesis import run_mathesis_leanscorer
from vcg_benchmark.reports import BenchmarkResult, write_reports


def _load_rows(run_dir: Path) -> list[BenchmarkResult]:
    path = run_dir / "results.jsonl"
    return [
        BenchmarkResult(**json.loads(line))
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _task_inputs() -> dict[str, str]:
    return {task.task_id: task.input for task in load_tasks(backend="lean")}


def _detail(available: bool, reason: str, metrics: dict[str, Any]) -> dict[str, Any]:
    return {
        "available": available,
        "reason": "" if available else reason,
        "raw": metrics,
    }


def refresh_run(run_dir: Path, *, timeout_sec: float, inputs: dict[str, str]) -> None:
    rows = _load_rows(run_dir)
    refreshed: list[BenchmarkResult] = []
    for index, row in enumerate(rows, start=1):
        metrics = dict(row.metrics)
        details = dict(metrics.get("metric_details") or {})
        if row.error or not row.prediction.strip():
            reason = "agent_error" if row.error else "empty_prediction"
            metrics["leanscorer"] = None
            details["leanscorer"] = _detail(False, reason, {})
        else:
            input_text = inputs.get(row.task_id)
            if input_text is None:
                raise KeyError(f"dataset input not found for {row.task_id}")
            result = run_mathesis_leanscorer(
                input_text,
                row.prediction,
                timeout_sec=timeout_sec,
            )
            score = result.metrics.get("score") if result.available else None
            available = result.available and isinstance(score, (int, float))
            reason = result.reason if not available else ""
            if result.available and not available:
                reason = "missing_numeric_score"
            metrics["leanscorer"] = float(score) if available else None
            details["leanscorer"] = _detail(available, reason, result.metrics)
        metrics["metric_details"] = details
        refreshed.append(replace(row, metrics=metrics))
        status = metrics["leanscorer"] if metrics["leanscorer"] is not None else details["leanscorer"]["reason"]
        print(f"{run_dir.name}: {index}/{len(rows)} {status}", flush=True)
    write_reports(refreshed, run_dir)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", type=Path, action="append", required=True)
    parser.add_argument("--timeout-sec", type=float, default=300.0)
    parser.add_argument("--provider", default="vertex_claude")
    args = parser.parse_args()
    os.environ["VCG_LEANSCORER_PROVIDER"] = args.provider
    inputs = _task_inputs()
    for run_dir in args.run_dir:
        refresh_run(run_dir, timeout_sec=args.timeout_sec, inputs=inputs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
