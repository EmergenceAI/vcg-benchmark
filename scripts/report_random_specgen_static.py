"""Publish explicitly partial structural metrics from saved random-run generations."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.metrics import metric_names
from vcg_benchmark.metrics.lean.fast import compute_fast_metrics
from vcg_benchmark.reports import BenchmarkResult, write_reports
from vcg_benchmark.dashboard import write_dashboard


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / ".eval-runs/random10-openai-20260909")
    args = parser.parse_args()
    out = args.out.resolve()
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    tasks = {t.task_id: t for t in load_tasks(backend="lean", stage="specgen")}
    names = metric_names("lean")
    results = []
    counts = {}
    for job, name, _, source in manifest["jobs"]:
        rows = [json.loads(line) for line in (out / job / "generations.jsonl").read_text(encoding="utf-8").splitlines()]
        expected = set(manifest["sample"][source])
        rows = {row["task_id"]: row for row in rows}
        assert set(rows) == expected, f"generation sample mismatch: {job}"
        counts[job] = len(rows)
        for task_id, row in rows.items():
            assert row["status"] == "success"
            assert row["metadata"]["provider"] == "openai"
            task = tasks[task_id]
            fast = compute_fast_metrics(task, row["output"], include_verina=False)
            metrics = {n: None for n in names}
            for key in ("normalized_exact_match", "signature_f1", "logical_atom_f1"):
                metrics[key] = fast[key]
            metrics["metric_details"] = {
                n: {"available": False, "reason": "pending_full_evaluation_memory_constraint", "raw": {}}
                for n in names if metrics[n] is None
            }
            results.append(BenchmarkResult(
                task_id=task_id, backend=task.backend, language=task.language,
                source_dataset=task.source_dataset, source_split=task.source_split,
                source_id=task.source_id, task_family_id=task.task_family_id,
                prediction=row["output"], reference=task.reference, metrics=metrics,
                agent={"name": name, "version": "random10-openai-v1", "provider": "openai",
                       "model": manifest["model"], "metric_report_phase": "partial_structural_only"},
                raw_output=row.get("raw_output", ""),
            ))
    write_reports(results, out / "static")
    write_dashboard(result_paths=[out / "static/results.jsonl"], out_dir=out / "dashboard",
                    title="PARTIAL: 10-row OpenAI comparison — structural metrics only")
    lines = ["# Partial 10-row VERINA/CLEVER OpenAI run", "",
             "25/25 compatible generations succeeded on 10 distinct rows (seed 20260909).",
             "OpenAI Responses API authentication was verified using OPENAI_API_KEY. Requested gpt-5.6; preflight resolved gpt-5.6-sol.", "",
             "Only the three structural metrics have been evaluated. All other metric values are pending, not failures or zero scores.",
             "Lean warm-up stalled under memory pressure: about 413 MB available and 35,759 pages/sec; about 1.04 GB available after stopping Lean.",
             "LeanAide is excluded because its separate Lean 4.22 environment is not built. VERINA's wrapper does not support CLEVER rows.", "",
             "Resume the full metric stage after freeing several GB of RAM:", "",
             "    .venv/Scripts/python.exe -u scripts/run_random_specgen.py --metrics-only", "",
             "The resumed stage reuses saved generations and verifies persistent Lean/Mathlib warm-up first.", "",
             "| Agent job | Successful generations |", "| --- | ---: |"]
    lines += [f"| {job} | {count}/5 |" for job, count in counts.items()]
    lines += ["", "[Partial dashboard](dashboard/index.html)", "", "[Partial aggregate table](static/summary.md)", ""]
    (out / "README.md").write_text("\n".join(lines), encoding="utf-8")
    table = ["# All metric values — partial structural evaluation", "", "Pending values are shown as null.", ""]
    for result in results:
        table += [f"## {result.agent['name']} — {result.task_id}", "", "| Metric | Value |", "| --- | --- |"]
        table += [f"| {n} | {json.dumps(result.metrics[n])} |" for n in names]
        table.append("")
    (out / "static/metrics.md").write_text("\n".join(table), encoding="utf-8")
    print(json.dumps({"generations": counts, "evaluations": len(results), "unique_rows": len({r.task_id for r in results}), "dashboard": str(out / "dashboard/index.html")}))


if __name__ == "__main__":
    main()
