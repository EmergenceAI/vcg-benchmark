#!/usr/bin/env python3
"""Re-run a small, stratified set of pathological cached LeanAide generations."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from typing import Any

from vcg_benchmark.agents import SubprocessAgent
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.lean import analyze_lean

DEFAULT_CACHE = Path(".eval-runs/lean-specgen-full-common-6073/leanaide/generations.jsonl")
PRIORITY_CASES = (
    ("beneficial-ai-foundation/vericoding", "LB0007"),
    ("beneficial-ai-foundation/vericoding", "LF0932"),
    ("beneficial-ai-foundation/vericoding", "LF2753"),
    ("beneficial-ai-foundation/vericoding", "LF4051"),
    ("sunblaze-ucb/verina", "verina_advanced_58"),
    ("sunblaze-ucb/verina", "verina_advanced_20"),
    (
        "amitayusht/clever",
        "def filter_by_substring(strings: List[str], substring: str) -> List[str]",
    ),
    ("amitayusht/clever", "def f(n: int) -> List[int]"),
    ("zzzzzhy/algoveri", "house_robber"),
    ("zzzzzhy/algoveri", "bellman_ford"),
)
SOURCE_QUOTAS = {
    "beneficial-ai-foundation/vericoding": 4,
    "sunblaze-ucb/verina": 2,
    "amitayusht/clever": 2,
    "zzzzzhy/algoveri": 2,
}


def load_pathological(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        metadata = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
        if metadata.get("leanaide_result") == "failure" or metadata.get("unparsed_passthrough"):
            rows.append(row)
    return rows


def source_parts(task_id: str) -> tuple[str, str]:
    remainder = task_id.removeprefix("specgen:lean:")
    for dataset in SOURCE_QUOTAS:
        prefix = f"{dataset}:"
        if remainder.startswith(prefix):
            source_id, _, _row_index = remainder[len(prefix):].rpartition(":")
            return dataset, source_id
    raise ValueError(f"unrecognized Lean task id: {task_id}")


def select_cases(rows: list[dict[str, Any]], count: int) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    used: set[str] = set()

    def add(row: dict[str, Any]) -> None:
        task_id = str(row["task_id"])
        if task_id not in used and len(selected) < count:
            selected.append(row)
            used.add(task_id)

    for dataset, source_id in PRIORITY_CASES:
        for row in rows:
            if source_parts(str(row["task_id"])) == (dataset, source_id):
                add(row)
                break
    for dataset, quota in SOURCE_QUOTAS.items():
        already = sum(source_parts(str(row["task_id"]))[0] == dataset for row in selected)
        for row in rows:
            if already >= quota:
                break
            if source_parts(str(row["task_id"]))[0] == dataset and str(row["task_id"]) not in used:
                add(row)
                already += 1
    for row in rows:
        add(row)
    return selected


def analyze(text: str) -> dict[str, Any]:
    result = analyze_lean(text, role="prediction", timeout_sec=180)
    return {
        "clean_elaboration": result.compile_ok is True,
        "compile_ok": result.compile_ok,
        "diagnostic_counts": result.diagnostic_counts(),
        "declarations": [asdict(declaration) for declaration in result.declarations],
        "annotations": result.annotations.to_json(),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--baseline-only", action="store_true")
    args = parser.parse_args()

    old_rows = select_cases(load_pathological(args.cache), args.count)
    wanted_ids = {str(row["task_id"]) for row in old_rows}
    tasks = {
        task.task_id: task
        for task in load_tasks(backend="lean", stage="specgen")
        if task.task_id in wanted_ids
    }
    args.out_dir.mkdir(parents=True, exist_ok=True)
    agent = SubprocessAgent(
        [".venv/bin/python", "scripts/leanaide_agent.py"],
        name="leanaide",
        version="pathological-refresh-v1",
        timeout_sec=3600,
    )
    comparisons = []
    for index, old in enumerate(old_rows, 1):
        dataset, source_id = source_parts(str(old["task_id"]))
        task = tasks[str(old["task_id"])]
        old_analysis = analyze(str(old.get("output", "")))
        row: dict[str, Any] = {
            "index": index,
            "source_dataset": dataset,
            "source_id": source_id,
            "old_task_id": old["task_id"],
            "old": {
                "output": old.get("output", ""),
                "metadata": old.get("metadata", {}),
                "latency_sec": old.get("latency_sec"),
                **old_analysis,
            },
        }
        if not args.baseline_only:
            refreshed = agent.run(task.agent_task)
            row["refreshed"] = {
                **asdict(refreshed),
                **(
                    analyze(refreshed.output)
                    if refreshed.output
                    else {
                        "clean_elaboration": False,
                        "compile_ok": False,
                        "diagnostic_counts": {},
                        "declarations": [],
                        "annotations": {},
                    }
                ),
            }
        comparisons.append(row)
        (args.out_dir / "comparisons.partial.json").write_text(
            json.dumps(comparisons, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print(
            f"{index:02d} {dataset}:{source_id} "
            f"old_clean={old_analysis['clean_elaboration']} "
            f"new_clean={row.get('refreshed', {}).get('clean_elaboration', 'not-run')}",
            flush=True,
        )

    (args.out_dir / "comparisons.json").write_text(
        json.dumps(comparisons, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    summary = {
        "count": len(comparisons),
        "old_clean": sum(row["old"]["clean_elaboration"] for row in comparisons),
        "refreshed_clean": (
            sum(row["refreshed"]["clean_elaboration"] for row in comparisons)
            if comparisons and "refreshed" in comparisons[0]
            else None
        ),
        "selected": [
            {"source_dataset": row["source_dataset"], "source_id": row["source_id"]}
            for row in comparisons
        ],
    }
    (args.out_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
