"""Reproduce the local external-tool checkouts and Python environment."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile
import tomllib
import urllib.request
import zipfile


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "external-tools.toml"


def run(*args: str, cwd: Path = ROOT) -> None:
    print("+", " ".join(args), flush=True)
    subprocess.run(args, cwd=cwd, check=True)


def git_output(repo: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], text=True, cwd=ROOT
    ).strip()


def sync_tools(config: dict) -> None:
    for name, tool in config["tools"].items():
        repo = ROOT / tool["path"]
        if not repo.exists():
            run("git", "clone", "--filter=blob:none", "--no-checkout", tool["repository"], str(repo))
        actual_origin = git_output(repo, "remote", "get-url", "origin")
        if actual_origin.rstrip("/").removesuffix(".git") != tool["repository"].rstrip("/").removesuffix(".git"):
            raise RuntimeError(f"{name}: unexpected origin {actual_origin}")
        if sys.platform == "win32":
            run("git", "-C", str(repo), "config", "core.longpaths", "true")
        head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True)
        # A --no-checkout clone has a HEAD but no index yet.
        initialized = bool(git_output(repo, "ls-files"))
        if not initialized or head.stdout.strip() != tool["commit"]:
            if initialized and git_output(repo, "status", "--porcelain"):
                raise RuntimeError(f"{name}: uncommitted changes; refusing to replace tool checkout")
            run("git", "-C", str(repo), "fetch", "origin", tool["commit"])
            run("git", "-C", str(repo), "checkout", "--detach", tool["commit"])
        for required in tool.get("required", []):
            if not (repo / required).exists():
                raise FileNotFoundError(f"{name}: missing required path {required}")


def setup_environment(config: dict, *, dev: bool = False) -> None:
    venv = ROOT / config["environment"]["venv"]
    if not venv.exists():
        run(sys.executable, "-m", "venv", str(venv))
    python = venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    run(str(python), "-m", "pip", "install", "--upgrade", "pip")
    constraints = ["-c", str(ROOT / "constraints-tested.txt")]
    extras = ".[upstream-specgen,dev]" if dev else ".[upstream-specgen]"
    run(str(python), "-m", "pip", "install", *constraints, "-e", extras)
    # COPRA/ITP's proof-search dependency tree includes ``editdistance``, which
    # has no Python 3.13 Windows wheel. CLEVER SpecGen imports these packages but
    # does not exercise that proof-search path, so install their packages only.
    compatible = config["environment"].get("compatible_dependencies", [])
    if compatible:
        run(str(python), "-m", "pip", "install", *constraints, *compatible)
    for package in config["environment"].get("no_dependency_packages", []):
        run(str(python), "-m", "pip", "install", *constraints, "--no-deps", package)
    for tool in config["tools"].values():
        if tool.get("editable_install"):
            command = [str(python), "-m", "pip", "install", *constraints, "-e", tool["path"]]
            if tool.get("no_dependencies"):
                command.append("--no-deps")
            run(*command)


def elan_asset(system: str, machine: str) -> str:
    arch = {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "aarch64", "aarch64": "aarch64"}.get(machine.lower())
    if not arch:
        raise ValueError(f"unsupported architecture: {machine}")
    target = {"Windows": "pc-windows-msvc.zip", "Linux": "unknown-linux-gnu.tar.gz", "Darwin": "apple-darwin.tar.gz"}.get(system)
    if not target or (system == "Windows" and arch != "x86_64"):
        raise ValueError(f"unsupported elan platform: {system}/{machine}")
    return f"elan-{arch}-{target}"


def setup_lean(config: dict, *, leanaide: bool = False, verify: bool = False) -> None:
    lean = config["lean"]
    runtime = ROOT / ".runtime"
    home = runtime / "elan"
    suffix = ".exe" if os.name == "nt" else ""
    elan = home / "bin" / ("elan" + suffix)
    os.environ["ELAN_HOME"] = str(home)
    os.environ["PATH"] = str(home / "bin") + os.pathsep + os.environ.get("PATH", "")
    if not elan.is_file():
        downloads = runtime / "downloads"
        downloads.mkdir(parents=True, exist_ok=True)
        asset = elan_asset(platform.system(), platform.machine())
        url = f"https://github.com/leanprover/elan/releases/download/v{lean['elan_version']}/{asset}"
        archive = downloads / asset
        print(f"Downloading {url}", flush=True)
        urllib.request.urlretrieve(url, archive)
        binary = "elan-init" + suffix
        installer = downloads / binary
        # Extract only the installer, never arbitrary archive paths or links.
        if asset.endswith(".zip"):
            with zipfile.ZipFile(archive) as bundle:
                names = [n for n in bundle.namelist() if Path(n).name == binary]
                if len(names) != 1:
                    raise RuntimeError("unexpected elan archive layout")
                installer.write_bytes(bundle.read(names[0]))
        else:
            with tarfile.open(archive) as bundle:
                members = [m for m in bundle.getmembers() if m.isfile() and Path(m.name).name == binary]
                if len(members) != 1:
                    raise RuntimeError("unexpected elan archive layout")
                installer.write_bytes(bundle.extractfile(members[0]).read())
        installer.chmod(0o755)
        run(str(installer), "-y", "--no-modify-path", "--default-toolchain", "none")
        (runtime / "elan-download.json").write_text(json.dumps({"url": url, "sha256": hashlib.sha256(archive.read_bytes()).hexdigest()}, indent=2) + "\n")
    run(str(elan), "toolchain", "install", lean["toolchain"])
    run(str(elan), "default", lean["toolchain"])
    mathlib = ROOT / lean["mathlib_path"]
    sync_tools({"tools": {"mathlib": {"path": lean["mathlib_path"], "repository": lean["mathlib_repository"], "commit": lean["mathlib_commit"], "required": ["lean-toolchain"]}}})
    lake = home / "bin" / ("lake" + suffix)
    run(str(lake), "exe", "cache", "get", cwd=mathlib)
    if leanaide:
        repo = ROOT / config["tools"]["LeanAide"]["path"]
        run(str(elan), "toolchain", "install", lean["leanaide_toolchain"])
        run("git", "submodule", "update", "--init", "--recursive", cwd=repo)
        os.environ.setdefault("LEAN_NUM_THREADS", "4")
        run(str(lake), "exe", "cache", "get", cwd=repo)
        run(str(lake), "build", "leanaide_process", cwd=repo)
        run(str(lake), "build", "leanaidecore/LeanAideCore", cwd=repo)
    if verify:
        python = ROOT / config["environment"]["venv"] / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        run(str(python), "scripts/check_lean_session.py", "--workspace", str(mathlib), "--output", str(runtime / "lean-session-check.json"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tools-only", action="store_true")
    parser.add_argument("--venv-only", action="store_true")
    parser.add_argument("--lean-only", action="store_true")
    parser.add_argument("--skip-lean", action="store_true")
    parser.add_argument("--with-leanaide", action="store_true", help="Also build LeanAide's separate Lean 4.22 runtime")
    parser.add_argument("--with-leanflow", action="store_true", help="Install the optional LeanFlow agent and dependencies")
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--verify", action="store_true", help="Run real warm Lean positive/negative/isolation checks")
    parser.add_argument("--respect-pip-config", action="store_true")
    args = parser.parse_args()
    if sys.version_info < (3, 13):
        parser.error("Python 3.13+ is required; invoke with python3.13 or py -3.13")
    if sum((args.tools_only, args.venv_only, args.lean_only)) > 1:
        parser.error("choose at most one of --tools-only, --venv-only, --lean-only")
    config = tomllib.loads(MANIFEST.read_text(encoding="utf-8"))
    if not args.with_leanflow:
        config["tools"] = {name: tool for name, tool in config["tools"].items() if not tool.get("optional")}
    if not args.respect_pip_config:
        os.environ.update(PIP_CONFIG_FILE=os.devnull, PIP_INDEX_URL="https://pypi.org/simple", PIP_EXTRA_INDEX_URL="")
    if not args.venv_only and not args.lean_only:
        sync_tools(config)
    if not args.tools_only and not args.lean_only:
        setup_environment(config, dev=args.dev)
    if not args.skip_lean and not args.tools_only and not args.venv_only:
        setup_lean(config, leanaide=args.with_leanaide, verify=args.verify)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
