"""Discover project-local runtime installations without downloading anything."""
import os
from pathlib import Path


def configure_local_runtime(root: Path | None = None) -> None:
    root = root or Path(__file__).resolve().parents[2]
    home = Path(os.environ.get("ELAN_HOME", str(root / ".runtime/elan")))
    binary = home / "bin"
    if (binary / ("lake.exe" if os.name == "nt" else "lake")).is_file():
        os.environ.setdefault("ELAN_HOME", str(home))
        parts = os.environ.get("PATH", "").split(os.pathsep)
        if str(binary) not in parts:
            os.environ["PATH"] = str(binary) + os.pathsep + os.environ.get("PATH", "")
    workspace = root / ".external-tools/mathlib-v4.20.0"
    if any((workspace / name).is_file() for name in ("lakefile.lean", "lakefile.toml")):
        os.environ.setdefault("VCG_GTED_LEAN_WORKSPACE", str(workspace))
    if os.name != "nt" and (root / ".runtime").is_dir():
        os.environ.setdefault("VCG_LAKE_SERVE_WRAPPER", str(root / ".runtime/gted-lake-serve"))
