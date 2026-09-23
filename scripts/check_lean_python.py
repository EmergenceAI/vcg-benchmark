"""Minimal, bounded Lean-through-Python smoke check."""
import json
from pathlib import Path
import subprocess
import shutil
import tempfile
from vcg_benchmark.runtime import configure_local_runtime

ROOT = Path(__file__).resolve().parents[1]
configure_local_runtime(ROOT)
lean = shutil.which('lean')
if not lean:
    raise SystemExit('Lean is not installed; run scripts/bootstrap_external_tools.py first')
with tempfile.TemporaryDirectory(prefix='vcg-lean-smoke-') as directory:
    source = Path(directory) / 'Smoke.lean'
    source.write_text('example : 1 + 1 = 2 := by decide\n#eval 1 + 1\n', encoding='utf-8')
    result = subprocess.run([str(lean), str(source)], capture_output=True, text=True,
                            encoding='utf-8', errors='replace', timeout=60)
    print(json.dumps({'command': [str(lean), str(source)], 'source': source.read_text(),
                      'exit_code': result.returncode, 'stdout': result.stdout,
                      'stderr': result.stderr}, indent=2))
    raise SystemExit(0 if result.returncode == 0 and result.stdout.strip() == '2' else 1)
