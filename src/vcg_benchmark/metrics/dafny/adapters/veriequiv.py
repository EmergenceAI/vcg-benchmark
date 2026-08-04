"""Adapter for VeriEquivBench's Dafny equivalence score.

VeriEquivBench builds a reverse "spec-to-code" Dafny harness. This adapter
keeps that optional dependency isolated and reports missing infrastructure
separately from ordinary model failures.
"""

from __future__ import annotations

from contextlib import contextmanager, redirect_stdout
from dataclasses import dataclass
from io import StringIO
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Iterator


@dataclass(frozen=True)
class EquivalenceScoreResult:
    """Normalized result for the VeriEquivBench equivalence score."""

    available: bool
    score: float | None
    reason: str = ""
    details: dict[str, Any] | None = None


def default_veriequiv_repo() -> Path | None:
    """Return the local VeriEquivBench checkout if present."""
    env_path = os.environ.get("VCG_VERIEQUIV_REPO")
    if env_path:
        path = Path(env_path).expanduser()
        return path if path.exists() else None
    path = Path(__file__).resolve().parents[5] / ".external-tools" / "VeriEquivBench"
    return path if (path / "metrics" / "equiv_reward.py").is_file() else None


@contextmanager
def _import_context(metrics_dir: Path) -> Iterator[None]:
    """Temporarily expose VeriEquivBench's metrics package on `sys.path`."""
    old_path = list(sys.path)
    sys.path.insert(0, str(metrics_dir))
    try:
        yield
    finally:
        sys.path[:] = old_path


def _verify_dafny(source: str, timeout_sec: float) -> tuple[bool | None, str]:
    """Verify generated Dafny harness text and return status plus output tail."""
    dafny = shutil.which("dafny")
    if not dafny:
        return None, "dafny_not_found"
    with tempfile.TemporaryDirectory(prefix="vcg-veriequiv-") as tmp:
        path = Path(tmp) / "Artifact.dfy"
        path.write_text(source + ("\n" if source and not source.endswith("\n") else ""), encoding="utf-8")
        try:
            proc = subprocess.run(
                [dafny, "verify", "--allow-warnings", str(path)],
                text=True,
                capture_output=True,
                timeout=timeout_sec,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return False, f"timeout_after_{timeout_sec:g}_sec"
    output = "\n".join(part for part in (proc.stdout, proc.stderr) if part.strip())
    return proc.returncode == 0, output[-4000:]


def compute_veriequiv_score(source: str, *, forward_verify_ok: bool | None, timeout_sec: float) -> EquivalenceScoreResult:
    """Compute VeriEquivBench's binary code/spec mutual-equivalence score.

    The score is 1.0 only when the generated artifact verifies normally and the
    official spec-to-code harness also verifies. Ordinary model failures are
    represented as 0.0; None is reserved for missing infrastructure.
    """
    repo = default_veriequiv_repo()
    if repo is None:
        return EquivalenceScoreResult(False, None, "missing_veriequivbench_repository")
    if shutil.which("dafny") is None:
        return EquivalenceScoreResult(False, None, "dafny_not_found")
    if forward_verify_ok is not True:
        # Missing or failed forward verification is a valid score of 0.0 when
        # the infrastructure exists; `None` is reserved for missing tools/repos.
        return EquivalenceScoreResult(
            True,
            0.0,
            "forward_verification_failed",
            {"forward_verify_ok": forward_verify_ok},
        )
    try:
        with _import_context(repo / "metrics"):
            from equiv_reward import create_spec_to_code_check  # type: ignore[import-not-found]

            capture = StringIO()
            with redirect_stdout(capture):
                harness = create_spec_to_code_check(source)
    except Exception as exc:
        return EquivalenceScoreResult(
            True,
            0.0,
            f"harness_generation_failed:{type(exc).__name__}:{exc}",
        )
    if not harness or not re.search(r"\bmethod\s+\w+_check\s*\(", harness):
        # Some artifacts do not give the upstream library enough structure to
        # produce a reverse check. Treat that as a scored failure, not infra
        # unavailability.
        return EquivalenceScoreResult(
            True,
            0.0,
            "no_spec_to_code_check_generated",
            {"harness": harness[-4000:] if isinstance(harness, str) else None},
        )
    reverse_ok, reverse_output = _verify_dafny(harness, timeout_sec)
    if reverse_ok is None:
        return EquivalenceScoreResult(False, None, reverse_output)
    return EquivalenceScoreResult(
        True,
        1.0 if reverse_ok else 0.0,
        "" if reverse_ok else "reverse_verification_failed",
        {
            "reverse_verify_ok": reverse_ok,
            "reverse_output": reverse_output,
            "harness_tail": harness[-4000:],
        },
    )
