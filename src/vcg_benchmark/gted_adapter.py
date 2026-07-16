"""Adapter for the official GTED implementation.

The official repository is imported in-process because it exposes useful Python
helpers but expects to be run from its own checkout. The adapter contains the
path and working-directory shims needed to keep that contained.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import json
import os
import signal
import shutil
import stat
import subprocess
import sys
from typing import Any, Iterator


@dataclass(frozen=True)
class GTEDResult:
    """Normalized GTED availability and metric payload."""

    available: bool
    metrics: dict[str, Any]
    reason: str = ""


@dataclass(frozen=True)
class GTEDNormalizationResult:
    """Result of GTED theorem rewriting plus variable expansion."""

    available: bool
    normalized: str | None = None
    reason: str = ""


def default_gted_repo() -> Path | None:
    """Return the local official GTED checkout if present."""
    env_path = os.environ.get("VCG_GTED_REPO")
    if env_path:
        path = Path(env_path).expanduser()
        return path if path.exists() else None
    project_root = Path(__file__).resolve().parents[2]
    path = project_root / ".external-tools" / "GTED"
    return path if (path / "main.py").is_file() else None


def default_gted_lean_workspace() -> Path | None:
    """Return the shared Lean/Mathlib workspace GTED should use."""
    env_path = os.environ.get("VCG_GTED_LEAN_WORKSPACE")
    if env_path:
        path = Path(env_path).expanduser()
        return path if (path / "lakefile.toml").is_file() else None
    shared = Path.home() / "lean-workspaces" / "mathlib-v4.20-global"
    return shared if (shared / "lakefile.toml").is_file() else None


@contextmanager
def _import_context(repo: Path) -> Iterator[None]:
    """Temporarily import modules as if execution started in the GTED repo."""
    old_path = list(sys.path)
    old_cwd = Path.cwd()
    sys.path.insert(0, str(repo))
    os.chdir(repo)
    try:
        yield
    finally:
        os.chdir(old_cwd)
        sys.path[:] = old_path


def _lake_serve_wrapper(workspace: Path) -> str | None:
    """Create a small wrapper matching GTED's expected Lean server command."""
    if shutil.which("lake") is None:
        return None
    wrapper = Path(os.environ.get("VCG_LAKE_SERVE_WRAPPER", "/tmp/vcg-benchmark-gted-lake-serve"))
    wrapper.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "--server" ]; then shift; fi\n'
        'exec lake serve -- "$@"\n',
        encoding="utf-8",
    )
    wrapper.chmod(wrapper.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return str(wrapper)


def _configure_gted_runtime(utils: Any) -> None:
    lean = shutil.which("lean")
    workspace = default_gted_lean_workspace()
    lake_server = _lake_serve_wrapper(workspace) if workspace is not None else None
    if lake_server:
        utils.LEAN_PATH = lake_server
    elif lean:
        utils.LEAN_PATH = lean
    if workspace is not None:
        utils.MATHLIB_PATH = str(workspace)
    # A comparison always contains two artifacts. Two workers let the official
    # character-by-character LSP extraction run in parallel without starting
    # the upstream default of ten heavyweight Mathlib servers.
    utils.NUM_SERVERS = int(os.environ.get("VCG_GTED_NUM_SERVERS", "2"))


def standardize_lean_with_gted(source: str) -> GTEDNormalizationResult:
    """Run GTED's official normalization stage on one Lean statement.

    This is Section 3.1 of the paper in library form: theorem rewriting via
    Lean LSP hover information, followed by GTED's variable/declaration
    expansion through ``Reorganizer``.
    """
    repo = default_gted_repo()
    if repo is None:
        return GTEDNormalizationResult(False, None, "missing_gted_repository")
    try:
        with _import_context(repo):
            import utils  # type: ignore[import-not-found]

            _configure_gted_runtime(utils)
            result = utils.syntax_standardization([""], [source])
    except Exception as exc:
        if isinstance(exc, IndexError) and "list index out of range" in str(exc):
            return GTEDNormalizationResult(
                False,
                None,
                "gted_no_hover_data:Lean LSP returned no hover ranges for theorem rewriting",
            )
        return GTEDNormalizationResult(
            False,
            None,
            f"gted_normalization_error:{type(exc).__name__}:{exc}",
        )
    if not result or not isinstance(result[0], str) or not result[0].strip():
        return GTEDNormalizationResult(False, None, "gted_empty_normalization_result")
    return GTEDNormalizationResult(True, result[0])


def _run_gted_library_in_process(reference: str, prediction: str) -> GTEDResult:
    """Run GTED in the current process; called only by the isolated worker."""
    repo = default_gted_repo()
    if repo is None:
        return GTEDResult(False, {}, "missing_gted_repository")
    try:
        with _import_context(repo):
            import utils  # type: ignore[import-not-found]
            from src.opter import OPTSimilarer  # type: ignore[import-not-found]

            _configure_gted_runtime(utils)
            normalized_reference, normalized_prediction = utils.syntax_standardization(
                ["", ""], [reference, prediction]
            )

            # GTED compares OPT trees extracted through its Lean/LSP pipeline.
            # Empty names are sufficient here because SpecGen only needs source
            # text similarity, not problem metadata from the GTED dataset.
            label_tree_result, predict_tree_result = utils.build_opt(
                ["", ""],
                ["", ""],
                [reference, prediction],
                [normalized_reference, normalized_prediction],
                extract_path=None,
                processed_path=None,
                opt_path=None,
                png_path=None,
            )
            raw = OPTSimilarer().similarer(data_a=label_tree_result, data_b=predict_tree_result)
    except Exception as exc:
        if isinstance(exc, IndexError) and "list index out of range" in str(exc):
            return GTEDResult(
                False,
                {},
                "gted_no_hover_data:Lean LSP returned no hover ranges for GTED OPT extraction",
            )
        return GTEDResult(False, {}, f"gted_library_error:{type(exc).__name__}:{exc}")
    if not raw:
        return GTEDResult(False, {}, "gted_empty_result")
    similarity = raw.get("similarity", raw.get("score", raw.get("ted_similarity")))
    distance = raw.get("distance", raw.get("ted", raw.get("edit_distance")))
    return GTEDResult(
        True,
        {
            "similarity": similarity,
            "distance": distance,
            "raw": raw,
            "normalized_reference": normalized_reference,
            "normalized_prediction": normalized_prediction,
        },
    )


def run_gted_library(reference: str, prediction: str, *, timeout_sec: float = 30.0) -> GTEDResult:
    """Run GTED in an isolated process with a hard wall-clock timeout."""
    repo = default_gted_repo()
    if repo is None:
        return GTEDResult(False, {}, "missing_gted_repository")
    payload = json.dumps({"reference": reference, "prediction": prediction})
    proc = subprocess.Popen(
        [sys.executable, "-m", "vcg_benchmark.gted_worker"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        stdout, stderr = proc.communicate(payload, timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        return GTEDResult(False, {}, f"timeout_after_{timeout_sec:g}_sec")
    if proc.returncode != 0:
        reason = (stderr or stdout or f"exit_code:{proc.returncode}").strip()
        return GTEDResult(False, {}, f"gted_worker_error:{reason[-500:]}")
    try:
        result = json.loads(stdout)
    except json.JSONDecodeError:
        return GTEDResult(False, {}, "gted_worker_malformed_json")
    if not isinstance(result, dict):
        return GTEDResult(False, {}, "gted_worker_json_not_object")
    return GTEDResult(
        bool(result.get("available")),
        result.get("metrics") if isinstance(result.get("metrics"), dict) else {},
        str(result.get("reason", "")),
    )
