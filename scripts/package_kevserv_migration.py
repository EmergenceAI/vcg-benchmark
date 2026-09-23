"""Snapshot portable source and saved generations, excluding machine runtimes."""
import hashlib
import json
from pathlib import Path
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / ".eval-runs/kevserv-transfer-20260910"
DEST.mkdir(parents=True, exist_ok=True)
files = []
for directory in ("src", "scripts", "datasets", "docs", "tests", ".eval-runs/random10-openai-20260909"):
    for path in (ROOT / directory).rglob("*"):
        if path.is_file() and not path.is_symlink() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            files.append(path)
for path in ROOT.iterdir():
    if path.is_file() and (path.suffix in {".py", ".md", ".toml", ".json", ".lock"} or path.name == ".gitignore"):
        files.append(path)
files = sorted(set(files))
manifest = {
    "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
    "source_remote": "https://github.com/EmergenceAI/vcg-benchmark.git",
    "includes_uncommitted_source": True,
    "excludes": [".git", ".venv", ".external-tools", "credentials", "unrelated evaluation runs"],
    "files": {},
}
archive = DEST / "vcg-benchmark-portable.tar.gz"
with tarfile.open(archive, "w:gz") as output:
    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        manifest["files"][relative] = hashlib.sha256(path.read_bytes()).hexdigest()
        output.add(path, arcname=relative, recursive=False)
manifest["archive_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
(DEST / "transfer-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"archive": str(archive), "files": len(files), "bytes": archive.stat().st_size,
                  "sha256": manifest["archive_sha256"]}), flush=True)
