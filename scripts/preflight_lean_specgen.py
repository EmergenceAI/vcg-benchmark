#!/usr/bin/env python3
"""Audit canonical BEq+/GTED projection coverage before paid generation."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path

from tqdm import tqdm

from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.lean import analyze_lean
from vcg_benchmark.metrics.lean.adapters.gted import project_gted_statement
from vcg_benchmark.metrics.lean.adapters.leaninteract import _as_theorem
from vcg_benchmark.metrics.lean.projection import (
    project_specgen_artifact,
    with_mathlib_context,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--strict-invalid-references",
        action="store_true",
        help="fail when source rows are not proposition-valued specifications",
    )
    parser.add_argument("--compile", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout-sec", type=float, default=1800)
    args = parser.parse_args()
    tasks = load_tasks(backend="lean", stage="specgen")
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    failures: list[dict[str, str]] = []
    canonical_sources: list[tuple[str, str, str]] = []
    for task in tqdm(
        tasks,
        desc="Reference projection",
        unit="row",
        dynamic_ncols=True,
    ):
        canonical = project_specgen_artifact(task, task.reference, role="reference")
        if not canonical.available:
            reason = f"canonical:{canonical.reason}"
            counts[task.source_dataset][reason] += 1
            failures.append({"task_id": task.task_id, "metric": "canonical", "reason": reason})
            continue
        canonical_sources.append((task.task_id, task.source_dataset, canonical.source))
        try:
            _as_theorem(canonical.source, "reference_spec")
            counts[task.source_dataset]["beq_ok"] += 1
        except Exception as exc:
            reason = f"{type(exc).__name__}:{exc}"
            counts[task.source_dataset][f"beq:{reason}"] += 1
            failures.append({"task_id": task.task_id, "metric": "beq", "reason": reason})
        gted = project_gted_statement(canonical.source, theorem_name="gted_reference")
        if gted.available:
            counts[task.source_dataset]["gted_ok"] += 1
        else:
            counts[task.source_dataset][f"gted:{gted.reason}"] += 1
            failures.append(
                {"task_id": task.task_id, "metric": "gted", "reason": gted.reason}
            )
    compilation_failures: list[dict[str, str]] = []
    if args.compile:
        def compile_reference(item: tuple[str, str, str]):
            task_id, source_dataset, source = item
            analysis = analyze_lean(
                with_mathlib_context(source),
                role="reference",
                timeout_sec=args.timeout_sec,
            )
            return task_id, source_dataset, analysis

        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
            futures = [executor.submit(compile_reference, item) for item in canonical_sources]
            for future in tqdm(
                as_completed(futures),
                total=len(futures),
                desc="Reference compilation",
                unit="row",
                dynamic_ncols=True,
            ):
                task_id, source_dataset, analysis = future.result()
                if analysis.compile_ok:
                    counts[source_dataset]["compile_ok"] += 1
                else:
                    reason = analysis.skipped_reason or "reference_compile_failed"
                    counts[source_dataset][f"compile:{reason}"] += 1
                    compilation_failures.append(
                        {"task_id": task_id, "metric": "compile", "reason": reason}
                    )
    report = {
        "total": len(tasks),
        "by_source": {source: dict(values) for source, values in sorted(counts.items())},
        "failure_count": len(failures),
        "invalid_reference_task_count": len({row["task_id"] for row in failures}),
        "invalid_reference_policy": "retain row; BEq and GTED unavailable as invalid_reference",
        "compilation_failure_count": len(compilation_failures),
        "compilation_failures": compilation_failures,
        "failures": failures,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                key: value
                for key, value in report.items()
                if key not in {"failures", "compilation_failures"}
            },
            indent=2,
        )
    )
    return 1 if compilation_failures or (failures and args.strict_invalid_references) else 0


if __name__ == "__main__":
    raise SystemExit(main())
