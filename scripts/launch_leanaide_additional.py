from pathlib import Path
import os, sys, subprocess, json, time, shutil
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ["OPENAI_API_KEY"]=os.environ["OPENAI_API_KEY"].strip()
os.environ["ELAN_HOME"]=str(ROOT/".runtime/elan")
os.environ["PATH"]=str(ROOT/".runtime/elan/bin")+os.pathsep+str(ROOT/".venv/bin")+os.pathsep+os.environ["PATH"]
os.environ["VCG_GENERATION_RETRY_DELAYS_SEC"]="5,15"
os.environ["VCG_LEANSCORER_PROVIDER"]="openai_responses"
out=ROOT/".eval-runs/leanaide-additional-linux-20260910"
out.mkdir(exist_ok=True)
shutil.copy2(ROOT/".eval-runs/random10-openai-20260909/openai-preflight.json",out/"openai-preflight.json")
command=[sys.executable,str(ROOT/"scripts/run_leanaide_additional.py"),"--out",str(out)]
subprocess.run(command+["--generation-only"],check=True)
print("Additional generation phase finished; waiting for original25 evaluation before metrics",flush=True)
while True:
    status=json.loads((ROOT/".eval-runs/random10-linux-20260910/status.json").read_text())
    if status["phase"] in ("complete","complete_with_errors"): break
    time.sleep(15)
subprocess.run(command+["--metrics-only"],check=True)
