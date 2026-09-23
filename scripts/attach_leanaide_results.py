"""Attach separately generated LeanAide rows after their evaluation completes."""
from pathlib import Path
import json, shutil, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from vcg_benchmark.reports import BenchmarkResult,write_reports
from vcg_benchmark.dashboard import write_dashboard
from vcg_benchmark.metrics import metric_names
run=ROOT/".eval-runs/leanaide-additional-linux-20260910"
out=ROOT/".eval-runs/remote-results-20260910"
status=json.loads((run/"status.json").read_text())
assert status["phase"] in ("complete","complete_with_errors"),status
extra=[]
paths=list(sorted((out/"original25").glob("*/results.jsonl")))
for p in sorted(run.glob("*/results.jsonl")):
    rows=[BenchmarkResult(**json.loads(x)) for x in p.read_text().splitlines()]
    assert len(rows)==5 and all(x.agent["metric_report_phase"]=="complete" for x in rows)
    for row in rows:
        if row.error and row.metrics.get("typecheck_ok") is None:
            row.metrics["metric_details"]["typecheck_ok"]={"available":False,"reason":"agent_error","raw":{"error":row.error}}
    jobout=out/"additional-leanaide"/p.parent.name
    write_reports(rows,jobout)
    for name in ("generation-manifest.json","generation-summary.json","generations.jsonl","generation-attempts.jsonl"):
        if (p.parent/name).exists():shutil.copy2(p.parent/name,jobout/name)
    extra.extend(rows)
    paths.append(jobout/"results.jsonl")
assert len(extra)==10
all_rows=[BenchmarkResult(**json.loads(x)) for p in paths for x in p.read_text().splitlines()]
write_reports(extra,out/"aggregate-additional-leanaide")
write_reports(all_rows,out/"aggregate-all")
write_dashboard(result_paths=paths,out_dir=out/"dashboard",title="10-row Lean SpecGen: 25 preserved + 10 separately generated LeanAide evaluations")
write_dashboard(result_paths=paths[:5],out_dir=out/"dashboard-original25",title="25 preserved generations evaluated on kevserv")
shutil.copy2(run/"manifest.json",out/"additional-leanaide"/"manifest.json")
shutil.copy2(run/"status.json",out/"additional-leanaide"/"status.json")
shutil.copy2(run/"runtime-provenance.json",out/"additional-leanaide"/"runtime-provenance.json")
shutil.copy2(ROOT/".eval-runs/leanaide-linux-service/server.log",out/"additional-leanaide"/"service-response-evidence.log")
readme=out/"README.md"
with readme.open("a") as f:
    f.write("\n## Separately generated LeanAide cohort\n\n10 additional Linux generation attempts/evaluations on the same sampled rows are under additional-leanaide/.\nThey use the built LeanAide agent with Lean 4.22.0 for generation, and Lean 4.20.0 for evaluation.\nThe main dashboard contains both cohorts with distinct agent labels; dashboard-original25/ preserves\nthe original 25-only view. Each additional row retains its own successful output or explicit failure.\n")
names=metric_names("lean")
lines=["# Additional LeanAide metrics","","| Job | Task ID | "+" | ".join(names)+" |","| --- | --- | "+" | ".join("---" for n in names)+" |"]
for p in paths[5:]:
    for line in p.read_text().splitlines():
        d=json.loads(line)
        lines.append("| "+p.parent.name+" | "+d["task_id"]+" | "+" | ".join(json.dumps(d["metrics"][n]) for n in names)+" |")
(out/"additional-row-metrics.md").write_text("\n".join(lines)+"\n")
print(json.dumps({"original":25,"additional_rows":len(extra),"additional_nonempty_outputs":sum(bool(x.prediction.strip()) for x in extra),"combined":len(all_rows)}))
