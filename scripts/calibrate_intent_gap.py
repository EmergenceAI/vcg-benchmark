"""Run synthetic intent-gap controls through the actual Lean metric pipeline.

These authored controls are diagnostic fixtures, not a human-reviewed benchmark
or an estimate of accuracy on real natural-language tasks.
"""

import argparse
import os
import json
import hashlib
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from vcg_benchmark.metrics.lean.fast import compute_fast_metrics
from vcg_benchmark.tasks import EvalTask
from vcg_benchmark.lean_session import LeanSessionPool, bind_session_pool


def calibration_task() -> EvalTask:
    return EvalTask.from_fields(
        task_id="synthetic-strictly-greater", input="For any integer x, return any integer y strictly greater than x.",
        reference="True\n\nresult > x", language="lean4", stage="specgen",
        source_dataset="sunblaze-ucb/verina", source_split="synthetic-calibration",
        source_id="synthetic-strictly-greater", task_family_id="synthetic-strictly-greater",
        license="Apache-2.0", backend="lean", metadata={
            "provenance": "locally authored synthetic control using VERINA encoding; not an upstream row",
            "signature": {
                "parameters": {"param_name": ["x"], "param_type": ["Int"]},
                "return_type": "Int",
            },
            "tests": {
                "input": ['{"x": -1}', '{"x": 0}', '{"x": 1}'],
                "expected": [[0, 1], [1, 2], [2, 3]],
                "unexpected": [[-1, -2], [0, -1], [1, 0]],
            },
        },
    )


# Scores are finite-test expectations, under a specification-equivalence target.
# A deterministic x+1 implementation can satisfy the intent; the exact-output
# specification excludes alternatives that the intent expressly permits.
CONTROLS = [
    ("aligned", "True\n\nresult > x", (1.0, 1.0, 1.0)),
    ("equivalent_rewrite", "True\n\nx < result", (1.0, 1.0, 1.0)),
    ("weak_boundary", "True\n\nresult ≥ x", (1.0, 0.5, 1.0)),
    ("over_specified", "True\n\nresult = x + 1", (0.5, 1.0, 1.0)),
    ("constant_true", "True\n\nTrue", (1.0, 0.0, 1.0)),
    ("constant_false", "True\n\nFalse", (0.0, 1.0, 1.0)),
    ("excluded_required_inputs", "x > 0\n\nresult > x", (1.0, 1.0, 0.333333)),
    ("false_precondition", "False\n\nresult > x", (1.0, 1.0, 0.0)),
]
SCORE_NAMES = ("positive_test_recall", "negative_test_rejection", "required_input_recall")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean-workspace", type=Path, required=True)
    parser.add_argument("--lean-bin-dir", type=Path, help="directory containing the matching Lean and Lake executables")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--timeout-sec", type=float, default=60)
    parser.add_argument("--transport", choices=["lsp", "cli"], default="lsp")
    parser.add_argument("--lean-import", default="Mathlib", help="Explicit evaluation import; Std suffices for these integer controls")
    args = parser.parse_args()
    if args.lean_bin_dir:
        os.environ["PATH"] = str(args.lean_bin_dir.resolve()) + os.pathsep + os.environ.get("PATH", "")
    def version(command: list[str]) -> str:
        try:
            result = subprocess.run(command, text=True, capture_output=True, timeout=10, check=False)
            return result.stdout.strip() if result.returncode == 0 else "unavailable"
        except (OSError, subprocess.TimeoutExpired):
            return "unavailable"

    environment = {
        "lean_version": version(["lean", "--version"]),
        "mathlib_commit": version(["git", "-C", str(args.lean_workspace), "rev-parse", "HEAD"]),
        "calibration_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "timeout_sec_per_evaluator": args.timeout_sec,
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    task = calibration_task()
    rows = []
    options = {"init_timeout_sec": 120}
    if args.lean_bin_dir:
        executable = args.lean_bin_dir.resolve() / ("lean.exe" if os.name == "nt" else "lean")
        paths = [args.lean_workspace.resolve()/'.lake/build/lib/lean']
        paths += sorted(args.lean_workspace.resolve().glob('.lake/packages/*/.lake/build/lib/lean'))
        options.update(command=[str(executable), '-j2', '--server'],
                       env={"LEAN_PATH": os.pathsep.join(map(str,paths))})
        environment['lean_search_paths'] = list(map(str,paths))
    environment['transport'] = args.transport
    environment['lean_import'] = args.lean_import
    if args.transport == 'cli':
        if not args.lean_bin_dir:
            parser.error('--transport cli requires --lean-bin-dir')
        from compiler_runtime import CompilerPool
        runtime = CompilerPool(args.lean_workspace, executable, args.out.parent/(args.out.stem + '_sources'))
    else:
        runtime = LeanSessionPool(**options)
    with runtime as pool:
        bind_session_pool(pool)
        try:
            for name, candidate, expected_values in CONTROLS:
                metrics = compute_fast_metrics(
                    task, candidate, lean_workspace=args.lean_workspace, timeout_sec=args.timeout_sec,
                    lean_import=args.lean_import,
                )
                expected = dict(zip(SCORE_NAMES, expected_values))
                matched = all(metrics.get(key) == value for key, value in expected.items())
                rows.append({"control": name, "candidate": candidate, "expected": expected,
                             "expectations_met": matched, "metrics": metrics})
                print(f"{name}: {'PASS' if matched else 'FAIL/UNAVAILABLE'}", flush=True)
        finally:
            bind_session_pool(None)
    report = {"schema_version": 1, "scope": "synthetic finite-test calibration only",
              "environment": environment,
              "task": task.to_json(), "lean_workspace": str(args.lean_workspace.resolve()),
              "all_expectations_met": all(row["expectations_met"] for row in rows), "controls": rows}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if report["all_expectations_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
