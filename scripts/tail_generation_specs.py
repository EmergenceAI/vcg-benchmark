#!/usr/bin/env python3
"""Follow a generations.jsonl file and pretty-print its spec fields."""

from __future__ import annotations

import argparse
from collections import deque
import json
from pathlib import Path
import sys
import time

from vcg_benchmark.datasets import load_tasks


def task_index() -> dict[str, object]:
    return {task.task_id: task for task in load_tasks(backend="lean", stage="specgen")}


def print_record(record: dict[str, object], tasks: dict[str, object]) -> None:
    task_id = str(record.get("task_id", ""))
    task = tasks.get(task_id)
    print("\n" + "=" * 88)
    print(f"TASK: {task_id}")
    print(f"STATUS: {record.get('status', '')}")
    if record.get("error"):
        print(f"ERROR: {record['error']}")
    print("\n--- NL SPEC ---")
    print(getattr(task, "input", "<task not found in bundled dataset>"))
    print("\n--- FL SPEC (GROUND TRUTH) ---")
    print(getattr(task, "reference", "<task not found in bundled dataset>"))
    print("\n--- FL SPEC (GENERATED / EXTRACTED) ---")
    print(str(record.get("output") or "<empty>"))
    sys.stdout.flush()


def follow(path: Path, *, initial_lines: int, poll_sec: float) -> None:
    tasks = task_index()
    with path.open(encoding="utf-8") as stream:
        if initial_lines:
            existing = deque(stream, maxlen=initial_lines)
            for line in existing:
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(record, dict):
                    print_record(record, tasks)
        while True:
            line = stream.readline()
            if not line:
                time.sleep(poll_sec)
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                print("\n[monitor] ignored incomplete/malformed JSONL line", file=sys.stderr)
                continue
            if isinstance(record, dict):
                print_record(record, tasks)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "run_dir",
        type=Path,
        help="directory containing generations.jsonl (for example an agent run directory)",
    )
    parser.add_argument(
        "--lines",
        type=int,
        default=10,
        help="number of existing records to print before following (default: 10; use 0 for new records only)",
    )
    parser.add_argument("--poll-sec", type=float, default=1.0)
    args = parser.parse_args()
    if args.lines < 0 or args.poll_sec <= 0:
        parser.error("--lines must be non-negative and --poll-sec must be positive")
    path = args.run_dir / "generations.jsonl"
    if not path.is_file():
        parser.error(f"missing generations.jsonl: {path}")
    try:
        follow(path, initial_lines=args.lines, poll_sec=args.poll_sec)
    except KeyboardInterrupt:
        print("\n[monitor] stopped", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
