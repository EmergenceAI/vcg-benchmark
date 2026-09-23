"""Package completed evaluations; repair saved judge formatting without API calls."""
from pathlib import Path
import json, hashlib, shutil, sys, importlib.util, collections
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from vcg_benchmark.reports import BenchmarkResult, write_reports
from vcg_benchmark.dashboard import write_dashboard
from vcg_benchmark.metrics import metric_names
from vcg_benchmark.metrics.lean.adapters.mathesis import repair_judge_box_format
source=ROOT/".eval-runs/random10-openai-20260909"
run=ROOT/".eval-runs/random10-linux-20260910"
out=ROOT/".eval-runs/remote-results-20260910"
status=json.loads((run/"status.json").read_text())
assert status["phase"] in ("complete","complete_with_errors"), status
out.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location("final_mathesis",ROOT/".external-tools/Mathesis/leanscorer.py")
lib=importlib.util.module_from_spec(spec)
spec.loader.exec_module(lib)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
all_rows=[]
paths=[]
repairs=[]
for p in sorted(run.glob("*/results.jsonl")):
    raw_rows=[json.loads(x) for x in p.read_text().splitlines()]
    assert len(raw_rows)==5
    result=[]
    for row in raw_rows:
        assert row["agent"]["metric_report_phase"]=="complete"
        detail=row["metrics"]["metric_details"].get("leanscorer",{})
        original=detail.get("raw",{}).get("raw",{})
        if original.get("prompt2_output"):
            repaired=repair_judge_box_format(original,lib)
            available=not repaired.get("error")
            score=repaired.get("lean_score") if available else None
            row["metrics"]["leanscorer"]=score
            row["metrics"]["metric_details"]["leanscorer"]={
                "available":available,"reason":"" if available else repaired["error"],
                "raw":{"score":score,"raw":repaired}}
            provenance={"source_results_sha256":sha(p),"source_results_path":str(p),
                "adapter_sha256":sha(ROOT/"src/vcg_benchmark/metrics/lean/adapters/mathesis.py"),
                "mode":"offline_saved_judge_response_reparse","new_api_calls":0,
                "original_score":original.get("lean_score"),"reparsed_score":score}
            row["agent"]["judge_format_repair"]=provenance
            repairs.append({"job":p.parent.name,"task_id":row["task_id"],**provenance})
        result.append(BenchmarkResult(**row))
    jobout=out/"original25"/p.parent.name
    write_reports(result,jobout)
    for name in ("generation-replay-provenance.json","generation-manifest.json"):
        shutil.copy2(p.parent/name,jobout/name)
    evidence=jobout/"source-generation-evidence"
    evidence.mkdir(exist_ok=True)
    for name in ("generations.jsonl","generation-manifest.json","generation-summary.json","generation-attempts.jsonl","api-calls.jsonl"):
        src=source/p.parent.name/name
        if src.exists(): shutil.copy2(src,evidence/name)
    shutil.copy2(p,jobout/"raw-linux-results-before-judge-reparse.jsonl")
    paths.append(jobout/"results.jsonl")
    all_rows.extend(result)
assert len(all_rows)==25
assert len({x.task_id for x in all_rows})==10
names=metric_names("lean")
assert len(names)==16,names
for row in all_rows:
    assert all(n in row.metrics for n in names)
write_reports(all_rows,out/"aggregate-original25")
write_dashboard(result_paths=paths,out_dir=out/"dashboard",title="10-row Lean SpecGen — 25 preserved generations evaluated on kevserv")
coverage={}
for n in names:
    vals=[x.metrics.get(n) for x in all_rows]
    reasons=collections.Counter(x.metrics.get("metric_details",{}).get(n,{}).get("reason","unavailable") for x in all_rows if x.metrics.get(n) is None or x.metrics.get(n)=="unavailable")
    coverage[n]={"available":sum(v is not None and v!="unavailable" for v in vals),"total":25,"unavailable_reasons":dict(reasons)}
(out/"metric-coverage.json").write_text(json.dumps(coverage,indent=2)+"\n")
(out/"judge-format-repairs.json").write_text(json.dumps(repairs,indent=2)+"\n")
for name in ("runtime-provenance.json","manifest.json","lean-warm-check.json","status.json"):
    shutil.copy2(run/name,out/name)
shutil.copy2(source/"manifest.json",out/"original-generation-run-manifest.json")
shutil.copy2(ROOT/"transfer-manifest.json",out/"transfer-manifest.json")
validation=out/"validation"
validation.mkdir(exist_ok=True)
for name in ("lean-session-check.json","gted-control.stdout","gted-control.stderr"):
    shutil.copy2(ROOT/"logs"/name,validation/name)
lines=["# Final metrics for the preserved 25 generations","","| Agent job | Task ID | "+" | ".join(names)+" |","| --- | --- | "+" | ".join("---" for n in names)+" |"]
for p in paths:
    for line in p.read_text().splitlines():
        d=json.loads(line)
        lines.append("| "+p.parent.name+" | "+d["task_id"]+" | "+" | ".join(json.dumps(d["metrics"][n]) for n in names)+" |")
(out/"all-row-metrics.md").write_text("\n".join(lines)+"\n")
(out/"README.md").write_text("""# Linux evaluation results

25 preserved successful generations, 10 distinct sampled rows (5 VERINA, 5 CLEVER; seed 20260909).
All 16 public metrics were attempted for every row. Unavailable metrics retain explicit reasons.
Open dashboard/index.html for the combined dashboard; all-row-metrics.md and metric-coverage.json
provide per-row values and availability. Per-job summaries and raw evidence are under original25/.

Generation provenance remains Windows/original-run provenance. Metrics ran on kevserv with
Lean 4.20.0 and Mathlib v4.20.0; runtime-provenance.json records installed packages.
Original generation files are copied as evidence and were never regenerated or edited.
The persistent Lean control reused one worker and rejected invalid proofs and declaration leakage.

The original Mathesis judge parser missed equivalent LaTeX boxed/text wrappers. Final LeanScorer
scores reparse saved completed responses with the same rating labels and unmodified upstream
Sugeno scoring rule. No API calls were made for this repair. Original scores/responses, source
hashes, and repair provenance remain available. Actual judge model: gpt-5.6-sol; requested
gpt-5.6 with medium reasoning through OpenAI Responses.

CLEVER rows lack VERINA-specific behavioral-test metadata; corresponding metrics are unavailable.
Other unavailable results include explicit-precondition requirements, ambiguous generated declarations,
and GTED extraction failures; consult each row's metric_details.
""")
print(json.dumps({"output":str(out),"rows":25,"unique_rows":10,"public_metrics":len(names),"judge_reparses":len(repairs),"coverage":coverage},indent=2))
