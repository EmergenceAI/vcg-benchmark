"""Real compiler transport for bounded evaluator checks when LSP is unavailable.

Uses the same metric-generated Lean source and parses actual Lean --json output.
No metric values are mocked, inferred from expectations, or repaired here.
"""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
from vcg_benchmark.lean_session import LeanResult

class CompilerPool:
    def __init__(self, workspace, executable, artifact_dir=None):
        self.workspace=Path(workspace).resolve()
        self.command=(str(Path(executable).resolve()),'-j2','--json')
        paths=[self.workspace/'.lake/build/lib/lean',*sorted(self.workspace.glob('.lake/packages/*/.lake/build/lib/lean'))]
        self.env={**os.environ,'LEAN_PATH':os.pathsep.join(map(str,paths))}
        self.artifact_dir=Path(artifact_dir) if artifact_dir else None
        self.count=0
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def get(self,workspace):
        assert Path(workspace).resolve()==self.workspace
        return self
    def check(self,source,timeout_sec):
        self.count+=1
        if self.artifact_dir:
            self.artifact_dir.mkdir(parents=True,exist_ok=True)
            (self.artifact_dir/f'check_{self.count:03d}.lean').write_text(source,encoding='utf-8')
        with tempfile.TemporaryDirectory(prefix='vcg-evaluator-') as d:
            f=Path(d)/'Check.lean';f.write_text(source,encoding='utf-8')
            start=time.monotonic()
            try:r=subprocess.run([*self.command,str(f)],cwd=self.workspace,env=self.env,text=True,
                                 encoding='utf-8',capture_output=True,timeout=timeout_sec)
            except subprocess.TimeoutExpired as e:raise TimeoutError('Lean CLI check timed out') from e
        diagnostics=[]
        for line in r.stdout.splitlines():
            try:v=json.loads(line)
            except ValueError:continue
            if not isinstance(v,dict):continue
            pos=v.get('pos',{})
            diagnostics.append({'message':str(v.get('data',v.get('message',''))),
                'severity':{'error':1,'warning':2,'information':3,'info':3}.get(v.get('severity'),3),
                'range':{'start':{'line':max(0,pos.get('line',1)-1),'character':pos.get('column',0)}}})
        if r.returncode and not any(d['severity']==1 for d in diagnostics):
            raise RuntimeError('Lean CLI failed: '+r.stderr[-1000:])
        return LeanResult(tuple(diagnostics),time.monotonic()-start,self.count)
