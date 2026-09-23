"""API-free, preflight-gated evaluation replay. Original results are read only."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.lean import analyze_lean
from vcg_benchmark.lean_session import bind_session_pool, LeanSessionPool
from vcg_benchmark.metrics.lean.fast import compute_fast_metrics
from vcg_benchmark.metrics.lean.contracts import extract_contract, ContractError
from vcg_benchmark.dashboard import write_dashboard
from compiler_runtime import CompilerPool
from calibrate_intent_gap import calibration_task, CONTROLS, SCORE_NAMES


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / ".eval-runs/experiments-20260910-161031/verina")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workspace", type=Path, default=ROOT / ".external-tools/mathlib-v4.20.0")
    parser.add_argument("--lean", type=Path, default=ROOT / ".external-tools/lean-runtime/lean-4.20.0-windows/bin/lean.exe")
    parser.add_argument("--transport", choices=["cli", "lsp"], default="cli")
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--diagnose-only", action="store_true")
    args = parser.parse_args()
    if args.out.exists() and (args.out / "manifest.json").exists():
        parser.error("use a fresh output directory to preserve earlier evaluations")
    tasks = {t.task_id: t for t in load_tasks(backend="lean")}
    saved = []
    input_hashes = {}
    for file in sorted(args.source.glob("*/results.jsonl")):
        input_hashes[str(file.resolve())] = hashlib.sha256(file.read_bytes()).hexdigest()
        for line in file.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            saved.append((file.parent.name, row))
    diagnostics = []
    for agent, row in saved:
        task = tasks[row["task_id"]]
        params = task.metadata["signature"]["parameters"]
        evidence = {"agent": agent, "task_id": task.task_id,
                    "historical_typecheck": row["metrics"].get("typecheck_ok"),
                    "original_prediction": row.get("prediction", "")}
        try:
            if not row.get("prediction"): raise ContractError("generation_unavailable")
            contract = extract_contract(row["prediction"], params["param_name"], params["param_type"], task.metadata["signature"]["return_type"])
            evidence.update(status="extracted_pending_compiler_check", extraction=contract.evidence())
        except ContractError as exc:
            evidence.update(status="extraction_unavailable", reason=str(exc))
        diagnostics.append(evidence)
    dump(args.out / "extraction_inventory.json", diagnostics)
    manifest = {"status": "diagnosed", "created_at": datetime.now(timezone.utc).isoformat(),
                "source_sha256": input_hashes, "new_generation": False, "llm_scoring": False,
                "excluded_metrics": {"leanscorer": "not_needed_for_this_experiment"},
                "extraction_counts": dict(Counter((d.get("reason") or d["extraction"]["strategy"]) for d in diagnostics)),
                "evaluator_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT / "src/vcg_benchmark/metrics/lean").glob("*") if p.suffix in {".py", ".lean"}}}
    dump(args.out / "manifest.json", manifest)
    if args.diagnose_only: return 0
    ids = sorted({r["task_id"] for _, r in saved if r["source_id"] not in {"verina_basic_15", "verina_basic_44"}},
                 key=lambda x: hashlib.sha256(("20260911:" + x).encode()).hexdigest())
    manifest["pilot_task_ids"] = ids[:5]
    manifest["selection"] = "lowest SHA256(20260911:task_id), excluding two demonstration tasks"
    manifest["transport"] = args.transport
    paths = [args.workspace / ".lake/build/lib/lean", *sorted(args.workspace.glob(".lake/packages/*/.lake/build/lib/lean"))]
    runtime = (CompilerPool(args.workspace, args.lean, args.out / "lean_sources") if args.transport == "cli" else
               LeanSessionPool(command=[str(args.lean.resolve()), "--server"], env={"LEAN_PATH": os.pathsep.join(str(p.resolve()) for p in paths)}, init_timeout_sec=600))
    with runtime as pool:
        bind_session_pool(pool)
        try:
            preflight = analyze_lean('import Mathlib\n#eval "VCG_PREFLIGHT:ok"\n', role="reference", lean_workspace=args.workspace, timeout_sec=args.timeout)
            manifest["preflight"] = {"compile_ok": preflight.compile_ok, "reason": preflight.skipped_reason,
                "diagnostics": [d.to_json() for d in preflight.diagnostics]}
            if not preflight.compile_ok:
                manifest["status"] = "blocked_environment_preflight"
                dump(args.out / "manifest.json", manifest)
                return 2
            controls = []
            for name, prediction, expected in CONTROLS:
                metrics = compute_fast_metrics(calibration_task(), prediction, lean_workspace=args.workspace, timeout_sec=args.timeout)
                controls.append({"name": name, "passed": tuple(metrics[k] for k in SCORE_NAMES) == expected, "metrics": metrics})
                dump(args.out / "controls.json", controls)
            if not all(c["passed"] for c in controls):
                manifest["status"] = "blocked_controls"
                dump(args.out / "manifest.json", manifest)
                return 3
            outputs = []
            for phase, selected in [("pilot", ids[:5]), ("cohort", ids[5:] if args.full else [])]:
                for task_id in selected:
                    for agent, old in saved:
                        if old["task_id"] != task_id: continue
                        row = dict(old)
                        metrics = dict(old["metrics"])
                        if old.get("prediction"):
                            revised = compute_fast_metrics(tasks[task_id], old["prediction"], lean_workspace=args.workspace, timeout_sec=args.timeout)
                            details = {**metrics.get("metric_details", {}), **revised.pop("metric_details", {})}
                            metrics.update(revised)
                            metrics["metric_details"] = details
                        metrics["leanscorer"] = None
                        metrics.setdefault("metric_details", {})["leanscorer"] = {"available": False, "reason": "not_needed_for_this_experiment"}
                        row["metrics"] = metrics
                        row["replay"] = {"phase": phase, "source_agent": agent, "retained_historical_metrics": ["typecheck_ok", "beq", "gted"], "prediction_sha256": hashlib.sha256(old.get("prediction", "").encode()).hexdigest()}
                        path = args.out / agent / "results.jsonl"
                        path.parent.mkdir(parents=True, exist_ok=True)
                        with path.open("a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=True) + "\n")
                        outputs.append(row)
                        print(phase, agent, task_id, flush=True)
                manifest["status"] = phase + "_complete"
                dump(args.out / "manifest.json", manifest)
            paths = sorted(args.out.glob("*/results.jsonl"))
            write_dashboard(result_paths=paths, out_dir=args.out / "dashboard")
            manifest["status"] = "complete" if args.full else "pilot_complete"
            manifest["rows"] = len(outputs)
            summary = {}
            for agent in sorted({r["replay"]["source_agent"] for r in outputs}):
                rows = [r for r in outputs if r["replay"]["source_agent"] == agent]
                summary[agent] = {"rows": len(rows), "behavior_available": sum(r["metrics"].get("behavioral_balanced_accuracy") is not None for r in rows),
                    "behavior_unavailable_reasons": dict(Counter(r["metrics"].get("metric_details", {}).get("positive_test_recall", {}).get("reason", "unspecified") for r in rows if r["metrics"].get("behavioral_balanced_accuracy") is None)),
                    "required_input_recall_available": sum(r["metrics"].get("required_input_recall") is not None for r in rows)}
            dump(args.out / "coverage_summary.json", summary)
            assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest() == h for p,h in input_hashes.items())
            dump(args.out / "manifest.json", manifest)
        finally:
            bind_session_pool(None)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
