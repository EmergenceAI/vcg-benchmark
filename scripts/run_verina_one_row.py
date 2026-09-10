"""Run one VERINA agent row with the full metric profile and print all values."""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
os.environ['PYTHONUTF8'] = '1'
sys.path.insert(0, str(ROOT / 'src'))
os.environ['PATH'] = str(ROOT / '.external-tools/lean-runtime/lean-4.20.0-windows/bin') + os.pathsep + str(Path(sys.executable).parent) + os.pathsep + os.environ.get('PATH', '')
os.environ['VCG_VERINA_TRACE_PATH'] = str(ROOT / '.eval-runs/verina-one-row-responses/api-calls.jsonl')

from vcg_benchmark.agents import SubprocessAgent
from vcg_benchmark.reports import run_benchmark
from vcg_benchmark.metrics import metric_names

report = run_benchmark(
    agent=SubprocessAgent(command=[sys.executable, str(ROOT / 'scripts/verina_vertex_specgen_agent.py')],
                          name='verina-upstream', version='one-row-smoke', timeout_sec=1200),
    out_dir=ROOT / '.eval-runs/verina-one-row-responses', backend='lean', stage='specgen',
    source_datasets={'sunblaze-ucb/verina'}, max_cases=1,
    lean_workspace=ROOT / '.external-tools/mathlib-v4.20.0', timeout_sec=60,
    show_progress=False, typecheck_workers=1, beq_workers=1, gted_workers=1,
)
for row in report.results:
    print(json.dumps(row.to_json(), ensure_ascii=True, indent=2), flush=True)
