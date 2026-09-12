"""Classify unavailable executions using original-source Lean checks."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "src"))
from vcg_benchmark.lean import analyze_lean, strip_markdown_fence
from vcg_benchmark.lean_session import LeanSessionPool, bind_session_pool
from vcg_benchmark.metrics.lean.contracts import masked, ContractError

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--run",type=Path,required=True)
parser.add_argument("--workspace",type=Path,required=True)
parser.add_argument("--lean",type=Path,required=True)
args=parser.parse_args()
out=args.run / "original-source-audit.jsonl"
if out.exists(): parser.error("audit already exists; preserve it")
if json.loads((args.run / "manifest.json").read_text())["status"] != "complete": parser.error("wait for complete replay")
paths=[args.workspace / ".lake/build/lib/lean",*sorted(args.workspace.glob(".lake/packages/*/.lake/build/lib/lean"))]
counts=Counter()
with LeanSessionPool(command=[str(args.lean),"--server"],env={"LEAN_PATH":os.pathsep.join(str(p.resolve()) for p in paths)},init_timeout_sec=600) as pool:
 bind_session_pool(pool)
 try:
  for file in sorted(args.run.glob("*/results.jsonl")):
   for line in file.read_text(encoding="utf-8").splitlines():
    row=json.loads(line)
    record={"agent":file.parent.name,"task_id":row["task_id"]}
    source=strip_markdown_fence(row.get("prediction", ""))
    if not source: record["classification"]="generation_unavailable"
    elif row["metrics"].get("behavioral_balanced_accuracy") is not None:
     record["classification"]="execution_available"
    else:
     try: clean=masked(source)
     except ContractError: clean=""
     if not clean or re.search(r"(?m)^\s*#|\b(?:unsafe|axiom|sorry|admit)\b",clean):
      record["classification"]="original_source_check_unsupported"
     else:
      analysis=analyze_lean("import Mathlib\n"+source+"\n",role="prediction",lean_workspace=args.workspace,timeout_sec=60)
      record["compile_ok"]=analysis.compile_ok
      record["classification"]=("valid_lean_evaluator_unavailable" if analysis.compile_ok else "original_lean_rejected" if analysis.compile_ok is False else "original_check_unavailable")
      record["reason"]=analysis.skipped_reason
      record["diagnostics"]=[d.to_json() for d in analysis.diagnostics]
     record["behavioral_unavailable_reason"]=row["metrics"].get("metric_details",{}).get("positive_test_recall",{}).get("reason", "missing_detail")
    counts[record["classification"]]+=1
    with out.open("a",encoding="utf-8") as f:f.write(json.dumps(record,ensure_ascii=True)+"\n")
   print(file.parent.name,dict(counts),flush=True)
 finally:bind_session_pool(None)
(args.run / "original-source-audit-summary.json").write_text(json.dumps(dict(counts),indent=2)+"\n",encoding="utf-8")
