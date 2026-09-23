from pathlib import Path
import hashlib,json,tarfile,difflib,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/".eval-runs/remote-results-20260910"
assert (out/"README.md").exists()
validation=out/"validation"
validation.mkdir(exist_ok=True)
for name in ("migration-tests.log","source-and-upstream-validation.json","leanaide-build.log","leanaide-core-build.log","leanaide-generation-failures.json","evaluation.log","leanaide-additional.log"):
    shutil.copy2(ROOT/"logs"/name,validation/name)
events={}
for name in ("evaluation.log","leanaide-additional.log"):
    rows=[]
    for line in (ROOT/"logs"/name).read_text(errors="replace").splitlines():
        if line.startswith("{"):
            try:
                value=json.loads(line)
                if "phase" in value and "time" in value: rows.append(value)
            except json.JSONDecodeError: pass
    events[name]=rows
(out/"runtime-events.json").write_text(json.dumps({"note":"Evaluation events include checkpoint resumes and diagnostic pauses; per-row evaluation_time_sec is the benchmark's defined metric, not end-to-end job wall time.","events":events},indent=2)+"\n")
code=out/"migration-code"
code.mkdir(exist_ok=True)
diffs=[]
with tarfile.open(ROOT/"vcg-benchmark-portable.tar.gz") as archive:
    originals={m.name:m for m in archive.getmembers() if m.isfile()}
    for folder in ("src","scripts","tests","docs"):
        for path in sorted((ROOT/folder).rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix not in (".py",".md"): continue
            relative=path.relative_to(ROOT).as_posix()
            before=archive.extractfile(originals[relative]).read() if relative in originals else b""
            after=path.read_bytes()
            if before==after:continue
            dest=code/relative
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(path,dest)
            diffs.extend(difflib.unified_diff(before.decode("utf-8").splitlines(True),after.decode("utf-8").splitlines(True),fromfile="original/"+relative,tofile="linux/"+relative))
(out/"migration.patch").write_text("".join(diffs))
shutil.copy2(ROOT/"docs/linux-generation-replay.md",out/"linux-generation-replay.md")
key=__import__("os").environ["OPENAI_API_KEY"].strip().encode()
files=[p for p in out.rglob("*") if p.is_file() and p.name!="artifact-manifest.json"]
assert all(key not in p.read_bytes() for p in files),"credential found in report package"
manifest={p.relative_to(out).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
(out/"artifact-manifest.json").write_text(json.dumps({"credential_scan_passed":True,"files":manifest},indent=2)+"\n")
bundle=ROOT/"remote-results-20260910.tar.gz"
with tarfile.open(bundle,"w:gz") as tar:
    for p in sorted(out.rglob("*")):
        if p.is_file():tar.add(p,arcname=p.relative_to(out).as_posix())
print(json.dumps({"archive":str(bundle),"sha256":hashlib.sha256(bundle.read_bytes()).hexdigest(),"files":len(manifest),"bytes":bundle.stat().st_size,"credential_scan_passed":True}))
