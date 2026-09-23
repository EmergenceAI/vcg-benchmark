"""Measure cold initialization and isolated warm Mathlib checks; no downloads."""
import argparse
import json
import os
from pathlib import Path
import time

from vcg_benchmark.lean_session import LeanSession


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--lean-bin", type=Path, help="Explicit matching portable Lean bin directory")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    options = {}
    if args.lean_bin:
        binary = args.lean_bin.resolve()
        options = {"command": [str(binary / ("lean.exe" if os.name == "nt" else "lean")), "--server"],
                   "env": {"PATH": str(binary) + os.pathsep + os.environ.get("PATH", ""),
                           "LEAN_PATH": os.pathsep.join(str(p) for p in [workspace / ".lake/build/lib/lean",
                                *sorted((workspace / ".lake/packages").glob("*/.lake/build/lib/lean"))])}}
    session = LeanSession(workspace, **options)
    started = time.monotonic()
    report = {"workspace": str(workspace), "command": session.command, "checks": []}
    try:
        session.init()
        report["initialization_sec"] = time.monotonic() - started
        print(json.dumps({"initialization_sec": report["initialization_sec"]}), flush=True)
        cases = [
            ("def privateAnswer : Nat := 37\nexample : 1 + 1 = 2 := by norm_num", True),
            ("example : 1 + 1 = 3 := by norm_num", False),
            ("def leaked : Nat := privateAnswer", False),
            ("example : 2 + 2 = 4 := by norm_num", True),
            ('#eval "VCG_PRE:true"', True),
        ]
        for source, expected in cases:
            result = session.check("import Mathlib\n" + source + "\n", timeout_sec=60)
            row = {"source": source, "ok": result.ok, "expected": expected,
                   "elapsed_sec": result.elapsed_sec, "diagnostics": result.diagnostics}
            report["checks"].append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
            if result.ok != expected:
                raise AssertionError(row)
        report["process_starts"] = session.starts
    finally:
        session.exit()
        if args.output:
            args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
