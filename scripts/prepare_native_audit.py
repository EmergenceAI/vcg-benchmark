"""Provision isolated pinned audit projects; never modify upstream checkouts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tomllib
import zipfile

import requests

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", choices=["verina", "clever"])
    parser.add_argument("--offline-finalize", action="store_true", help="Use installed cache; compile helper and write provenance without downloads")
    args = parser.parse_args()
    config = tomllib.loads((ROOT / "external-tools.toml").read_text())
    pin = config["tools"][args.source]["commit"]
    repository = "trishullab/clever" if args.source == "clever" else "sunblaze-ucb/verina"
    def committed_file(path):
        # Reading an unhydrated OneDrive placeholder can block indefinitely.
        response = requests.get(f"https://raw.githubusercontent.com/{repository}/{pin}/{path}", timeout=60)
        response.raise_for_status()
        return response.content
    upstream = ROOT / ".external-tools" / args.source
    if args.source == "clever":
        upstream /= "src/lean4"
    version = (upstream / "lean-toolchain").read_text().strip().split(":v")[-1]
    runtime_root = ROOT / ".external-tools/lean-runtime"
    runtime = runtime_root / f"lean-{version}-windows"
    project = ROOT / ".external-tools/audit-native" / args.source
    project.mkdir(parents=True, exist_ok=True)
    for name in ("lean-toolchain", "lakefile.lean", "lake-manifest.json"):
        destination = project / name
        repo_path = f"src/lean4/{name}" if args.source == "clever" else name
        # Offline finalization reuses the pinned config validated during setup;
        # the upstream OneDrive checkout may now contain unhydrated files.
        data = destination.read_bytes() if args.offline_finalize else committed_file(repo_path)
        if destination.exists() and destination.stat().st_size and destination.read_bytes().replace(b"\r\n", b"\n") != data.replace(b"\r\n", b"\n"):
            raise RuntimeError(f"Audit project configuration differs: {destination}")
        if not destination.exists() or not destination.stat().st_size:
            destination.write_bytes(data)
    if args.source == "clever":
        (project / "Imports").mkdir(exist_ok=True)
        path = project / "Imports/AllImports.lean"
        if not path.exists():
            path.write_bytes(committed_file("src/lean4/Imports/AllImports.lean"))
    archive = runtime_root / f"lean-{version}-windows.zip"
    provenance = {"source": args.source, "version": version, "project": str(project)}
    if args.offline_finalize and not (runtime / "bin/lean.exe").exists():
        raise RuntimeError("Offline finalization requires an installed runtime")
    if not (runtime / "bin/lean.exe").exists():
        response = requests.get(f"https://api.github.com/repos/leanprover/lean4/releases/tags/v{version}", timeout=60)
        response.raise_for_status()
        asset = next(a for a in response.json()["assets"] if a["name"] == archive.name)
        if not archive.exists() or archive.stat().st_size != asset["size"]:
            print(f"Downloading {archive.name}: {asset['size']/1e6:.0f} MB", flush=True)
            offset = archive.stat().st_size if archive.exists() else 0
            headers = {"Range": f"bytes={offset}-"} if offset else {}
            with requests.get(asset["browser_download_url"], headers=headers, stream=True, timeout=120) as download:
                download.raise_for_status()
                resume = offset and download.status_code == 206
                if resume and not download.headers.get("Content-Range", "").startswith(f"bytes {offset}-"):
                    raise RuntimeError("Unexpected download range")
                with archive.open("ab" if resume else "wb") as stream:
                    for chunk in download.iter_content(1024 * 1024):
                        stream.write(chunk)
            if archive.stat().st_size != asset["size"]:
                raise RuntimeError("Incomplete runtime download; rerun to resume")
        digest = hashlib.file_digest(archive.open("rb"), "sha256").hexdigest()
        if asset.get("digest") and asset["digest"] != "sha256:" + digest:
            raise RuntimeError("Runtime archive digest mismatch")
        provenance["runtime_archive_sha256"] = digest
        with zipfile.ZipFile(archive) as bundle:
            required = sum(info.file_size for info in bundle.infolist())
            free = shutil.disk_usage(runtime_root).free
            if required + 2_000_000_000 > free:
                raise RuntimeError(f"Insufficient free disk for runtime plus cache reserve: {free} bytes free")
            for name in bundle.namelist():
                if not (runtime_root / name).resolve().is_relative_to(runtime_root.resolve()):
                    raise RuntimeError("Unsafe archive path")
            print(f"Extracting runtime: {required/1e9:.2f} GB", flush=True)
            bundle.extractall(runtime_root)
    env = dict(os.environ)
    env["PATH"] = str(runtime / "bin") + os.pathsep + env.get("PATH", "")
    env["MATHLIB_CACHE_DIR"] = str(project / ".cache/mathlib")
    env["LAKE_HOME"] = str(project / ".lake-home")
    # Lake otherwise clones full repository histories, which are unnecessary
    # for a frozen source audit. Materialize only each lockfile commit.
    manifest = json.loads((project / "lake-manifest.json").read_text())
    for package in manifest["packages"]:
        target = project / ".lake/packages" / package["name"]
        if args.offline_finalize and not target.exists():
            raise RuntimeError(f"Missing installed dependency: {target}")
        if not target.exists():
            print(f"Fetching pinned {package['name']} (shallow)", flush=True)
            target.mkdir(parents=True)
            subprocess.run(["git", "init", str(target)], check=True, stdout=subprocess.DEVNULL)
            subprocess.run(["git", "-C", str(target), "remote", "add", "origin", package["url"]], check=True)
            subprocess.run(["git", "-C", str(target), "fetch", "--depth=1", "origin", package["rev"]], check=True)
            subprocess.run(["git", "-C", str(target), "checkout", "--detach", "FETCH_HEAD"], check=True)
    command = [str(runtime / "bin/lake.exe"), "exe", "cache", "get"]
    if args.source == "clever" and not args.offline_finalize:
        # Use the pinned cache API directly: getFiles additionally downloads
        # the ProofWidgets browser UI, which headless typechecking does not use.
        # Leave all dependency sources and their Lean cache hashes unchanged.
        subprocess.run([str(runtime / "bin/lake.exe"), "build", "cache"], cwd=project, env=env, check=True)
        cache_script = project / "AuditLeanCache.lean"
        cache_script.write_text('''import Cache.Requests
open Cache IO Hashing Requests System in
def main : IO Unit := CacheM.run do
  checkForToolchainMismatch
  let sourceFile ← Lean.findLean (← read).srcSearchPath `Mathlib
  let roots := ({} : Std.HashMap Lean.Name FilePath).insert `Mathlib sourceFile
  let memo ← getHashMemo roots
  let goodCurl ← validateCurl
  validateLeanTar
  downloadFiles MATHLIBREPO memo.hashMap false goodCurl (warnOnMissing := true)
  unpackCache memo.hashMap false
''', encoding="utf-8")
        command = [str(runtime / "bin/lake.exe"), "env", "lean", "--run", str(cache_script)]
    if not args.offline_finalize:
        print("Fetching pinned compiled Mathlib cache", flush=True)
        subprocess.run(command, cwd=project, env=env, check=True)
    if args.source == "clever":
        target = project / ".lake/build/lib/lean/Imports/AllImports.olean"
        target.parent.mkdir(parents=True, exist_ok=True)
        env["LEAN_PATH"] = os.pathsep.join(("\\\\?\\" if os.name == "nt" else "") + str(p) for p in [project / ".lake/build/lib/lean",
            *sorted((project / ".lake/packages").glob("*/.lake/build/lib/lean"))])
        subprocess.run([str(runtime / "bin/lean.exe"), "-j2", "-o", str(target), "Imports/AllImports.lean"],
                       cwd=project, env=env, check=True)
        provenance["cache_mode"] = "pinned Lean cache API; skips ProofWidgets browser release"
    provenance["lean_version"] = subprocess.check_output([str(runtime / "bin/lean.exe"), "--version"], text=True).strip()
    provenance["manifest_sha256"] = hashlib.sha256((project / "lake-manifest.json").read_bytes()).hexdigest()
    (project / "audit-environment.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(json.dumps(provenance), flush=True)


if __name__ == "__main__":
    main()
