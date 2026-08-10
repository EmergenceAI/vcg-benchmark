"""Shared, prompt-agnostic plumbing for pinned upstream SpecGen agents."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]


def env(name: str, default: str = "") -> str:
    return os.environ.get(name, "").strip() or default


def clean_model(value: str) -> str:
    value = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", value)
    return value.replace("[1m]", "").strip()


def vertex_config() -> tuple[str, str, str]:
    project = env("ANTHROPIC_VERTEX_PROJECT_ID") or env("GOOGLE_CLOUD_PROJECT")
    project = project or env("GCLOUD_PROJECT") or "aip-claude-code-dev"
    location = (
        env("VCG_CLAUDE_VERTEX_REGION")
        or env("ANTHROPIC_VERTEX_REGION")
        or env("ANTHROPIC_VERTEX_LOCATION")
        or env("GOOGLE_CLOUD_LOCATION")
        or env("CLOUD_ML_REGION")
        or env("VERTEX_LOCATION")
        or "us-east5"
    )
    if location.lower() == "global":
        location = "us-east5"
    model = clean_model(
        env("ANTHROPIC_DEFAULT_SONNET_MODEL")
        or env("CLAUDE_VERTEX_MODEL")
        or "claude-sonnet-4-5"
    )
    return project, location, model


def git_revision(repo: Path) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "HEAD"],
        text=True,
        capture_output=True,
        check=False,
        timeout=10,
    )
    return proc.stdout.strip() if proc.returncode == 0 else "unknown"


def require_revision(repo: Path, expected: str) -> str:
    actual = git_revision(repo)
    if actual != expected and env("VCG_ALLOW_UPSTREAM_DRIFT", "0") != "1":
        raise RuntimeError(
            f"upstream revision drift for {repo}: expected {expected}, got {actual}; "
            "check out the pinned commit or set VCG_ALLOW_UPSTREAM_DRIFT=1 for "
            "an explicitly non-reproduction experiment"
        )
    return actual


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_upstream_repo(env_name: str, relative_default: str) -> Path:
    repo = Path(env(env_name, str(REPO_ROOT / relative_default))).resolve()
    if not repo.is_dir():
        raise FileNotFoundError(
            f"missing upstream repository {repo}; clone the official repository "
            f"or set {env_name}"
        )
    return repo


def read_task(*, expected_source: str) -> dict[str, Any]:
    import sys

    task = json.load(sys.stdin)
    if not isinstance(task, dict):
        raise TypeError("benchmark task must be a JSON object")
    if str(task.get("stage", "specgen")).lower() != "specgen":
        raise ValueError("upstream generator only supports stage='specgen'")
    if str(task.get("source_dataset", "")) != expected_source:
        raise ValueError(
            f"upstream generator requires source_dataset={expected_source!r}"
        )
    if not str(task.get("input", "")).strip():
        raise ValueError("benchmark task has empty input")
    return task


def emit_error(exc: Exception) -> int:
    print(json.dumps({"output": "", "error": str(exc)}))
    return 0
