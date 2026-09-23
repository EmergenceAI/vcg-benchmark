"""Real Lean regression controls for extraction and unavailable outcomes."""
import json
import argparse
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "src"))
from compiler_runtime import CompilerPool
from calibrate_intent_gap import calibration_task
from vcg_benchmark.lean_session import bind_session_pool
from vcg_benchmark.metrics.lean.fast import compute_fast_metrics
workspace = ROOT / ".external-tools/mathlib-v4.20.0"
lean = ROOT / ".external-tools/lean-runtime/lean-4.20.0-windows/bin/lean.exe"
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--out",type=Path,required=True)
parser.add_argument("--only")
args=parser.parse_args()
out=args.out
if (out / "results.json").exists(): parser.error("use a fresh output directory")
out.mkdir(parents=True,exist_ok=True)
controls = [
 ("candidate_import", "import Std\ndef f_precond (x : Int) : Prop := True\ndef f_postcond (x : Int) (result : Int) (h : f_precond x) : Prop := result > x", 1.0, 1.0),
 ("specialized_input_forall", "def problem_spec (impl : Int -> Int) : Prop := forall x : Int, True -> impl x > x", 1.0, 1.0),
 ("attributed_dependent", "@[reducible, simp]\ndef f_precond (x : Int) : Prop := True\n\n@[reducible, simp]\ndef f_postcond (x : Int) (result : Int) (h : f_precond x) : Prop := result > x", 1.0, 1.0),
 ("helper_dependency", "def helper (x : Int) : Int := x + 1\ndef problem_spec (impl : Int -> Int) (x : Int) : Prop := impl x >= helper x", 1.0, None),
 ("false_dependent_precondition", "def f_precond (x : Int) : Prop := False\ndef f_postcond (x : Int) (result : Int) (h : f_precond x) : Prop := result > x", None, 0.0),
 ("unbounded_quantifier", "True\n\nforall n : Nat, n = 0", None, 1.0),
 ("malformed_predicate", "True\n\n@ broken", None, 1.0),
]
report=[]
with CompilerPool(workspace,lean,out / "sources") as pool:
 bind_session_pool(pool)
 try:
  for name,source,behavior,recall in controls:
   if args.only and name != args.only: continue
   metrics=compute_fast_metrics(calibration_task(),source,lean_workspace=workspace,timeout_sec=60,lean_import="Std")
   passed=metrics["behavioral_balanced_accuracy"]==behavior and metrics["required_input_recall"]==recall
   report.append({"name":name,"passed":passed,"expected_behavior":behavior,"expected_recall":recall,"metrics":metrics})
   (out / "results.json").write_text(json.dumps(report,indent=2,ensure_ascii=True),encoding="utf-8")
   print(name,passed,flush=True)
 finally: bind_session_pool(None)
raise SystemExit(0 if all(r["passed"] for r in report) else 1)
