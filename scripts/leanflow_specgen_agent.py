#!/usr/bin/env python3
"""Adapt LeanFlow's document formalizer to the benchmark subprocess protocol.

LeanFlow is intentionally project-oriented: it reads a local source document and
edits a registered Lean project.  This adapter preserves that upstream contract
inside a disposable project and returns the generated Lean files as one opaque
agent response.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any

import yaml

from leanflow_usage import summarize_usage

from llm_provider import model_name, openai_api_key, openai_config, provider_name
from upstream_agent_common import emit_error, env, require_upstream_repo, require_revision


UPSTREAM_COMMIT = "d4eccaa6628c718030cd0d641a87c93a3b781157"
ADAPTER_VERSION = "leanflow-document-specgen-v1"


def validate_task(task: object) -> dict[str, Any]:
    """Validate and return one Lean SpecGen benchmark task."""
    if not isinstance(task, dict):
        raise TypeError("benchmark task must be a JSON object")
    if str(task.get("backend", "")).lower() != "lean":
        raise ValueError("LeanFlow adapter requires backend='lean'")
    if str(task.get("stage", "specgen")).lower() != "specgen":
        raise ValueError("LeanFlow adapter requires stage='specgen'")
    if not str(task.get("input", "")).strip():
        raise ValueError("benchmark task has empty input")
    return task


def render_source_document(task: dict[str, Any]) -> str:
    """Render an opaque benchmark task as the source document LeanFlow expects."""
    payload = {
        "task_id": str(task.get("task_id", "")),
        "source_dataset": str(task.get("source_dataset", "")),
        "source_id": str(task.get("source_id", "")),
        "informal_task": str(task.get("input", "")),
        "structured_metadata": task.get("metadata", {}),
    }
    body = json.dumps(payload, ensure_ascii=False, indent=2)
    # A benchmark row is untrusted input; prevent it from closing the TeX
    # verbatim block and injecting document commands.
    body = body.replace(r"\end{verbatim}", r"\textbackslash end\{verbatim\}")
    return (
        "\\documentclass{article}\n"
        "\\begin{document}\n"
        "\\section*{Lean specification-generation task}\n"
        "Formalize the behavioral contract described by this benchmark record.\n"
        "\\begin{verbatim}\n"
        f"{body}\n"
        "\\end{verbatim}\n"
        "\\end{document}\n"
    )


def formalization_prompt() -> str:
    """Return task guidance layered on LeanFlow's upstream formalization skill."""
    return (
        "Treat the source document as one benchmark item. Generate only the Lean declarations "
        "needed to state its behavioral specification. Preserve the supplied implementation "
        "signature and use the implementation parameter name `impl` when the record supplies a "
        "function signature. Definitions and theorem statements may contain intentional `sorry`; "
        "do not spend time proving them. Do not use external solution repositories or prior "
        "benchmark answers. Finish after the generated Lean project builds and the statement/source "
        "review gate passes."
    )


def _file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot_lean_files(project: Path) -> dict[str, str]:
    """Return content hashes for source Lean files, excluding dependency caches."""
    return {
        path.relative_to(project).as_posix(): _file_digest(path)
        for path in project.rglob("*.lean")
        if ".lake" not in path.parts and ".leanflow" not in path.parts
    }


def collect_generated_lean(project: Path, before: dict[str, str]) -> tuple[str, list[str]]:
    """Collect new or changed Lean sources in stable path order."""
    selected: list[tuple[str, str]] = []
    for path in project.rglob("*.lean"):
        if ".lake" in path.parts or ".leanflow" in path.parts:
            continue
        relative = path.relative_to(project).as_posix()
        if before.get(relative) == _file_digest(path):
            continue
        selected.append((relative, path.read_text(encoding="utf-8")))
    selected.sort(key=lambda item: item[0])
    output = "\n\n".join(
        f"-- LeanFlow generated file: {relative}\n{source.rstrip()}"
        for relative, source in selected
    ).strip()
    return output, [relative for relative, _ in selected]


def initialize_project(project: Path) -> None:
    """Register the disposable Lean project without running optional setup downloads."""
    state = project / ".leanflow"
    for name in ("runtime", "cache", "workflows"):
        (state / name).mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema_version": 1,
        "name": "vcg-leanflow-task",
        "kind": "lean4",
        "lean_root": ".",
        "created_at": "1970-01-01T00:00:00+00:00",
        "paths": {
            "runtime": ".leanflow/runtime",
            "cache": ".leanflow/cache",
            "workflows": ".leanflow/workflows",
        },
        "source": {"mode": "init", "template_source": ""},
        "blueprint": {"markers": ["lean-toolchain", "lakefile.toml"]},
    }
    (state / "project.yaml").write_text(
        yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8"
    )


def provider_environment() -> tuple[str, str, dict[str, str]]:
    """Map the benchmark provider selection onto a LeanFlow runtime route."""
    override = env("VCG_LEANFLOW_PROVIDER")
    if override:
        return override, env("VCG_LEANFLOW_MODEL", model_name()), {}
    if provider_name() != "openai":
        raise RuntimeError(
            "LeanFlow currently maps the benchmark's OpenAI-compatible route only; "
            "set VCG_LEANFLOW_PROVIDER and VCG_LEANFLOW_MODEL to opt into another "
            "upstream LeanFlow provider"
        )
    base_url, model = openai_config()
    return (
        "custom",
        env("VCG_LEANFLOW_MODEL", model),
        {
            "LEANFLOW_OPENAI_BASE_URL": base_url,
            "LEANFLOW_OPENAI_API_KEY": openai_api_key(),
        },
    )


def run(task: dict[str, Any]) -> dict[str, Any]:
    """Run one task through the pinned upstream LeanFlow formalize workflow."""
    repo = require_upstream_repo("VCG_LEANFLOW_REPO", ".external-tools/LeanFlow")
    revision = require_revision(repo, UPSTREAM_COMMIT)
    template = Path(
        env(
            "VCG_LEANFLOW_TEMPLATE_PROJECT",
            str(repo / "testdata" / "workflow_projects" / "DocFormalizationDemo"),
        )
    ).resolve()
    if not (template / "lakefile.toml").is_file() or not (template / "lean-toolchain").is_file():
        raise FileNotFoundError(f"LeanFlow template is not a Lean project: {template}")

    provider, model, provider_env = provider_environment()
    timeout = float(task.get("timeout_sec") or env("LEANFLOW_AGENT_TIMEOUT_SEC", "1800"))
    with tempfile.TemporaryDirectory(prefix="vcg-leanflow-") as temporary:
        project = Path(temporary) / "project"
        shutil.copytree(
            template,
            project,
            ignore=shutil.ignore_patterns(".git", ".lake", ".leanflow", "docs"),
        )
        initialize_project(project)
        docs = project / "docs"
        docs.mkdir()
        source = docs / "benchmark_task.tex"
        source.write_text(render_source_document(task), encoding="utf-8")
        before = snapshot_lean_files(project)

        child_env = dict(os.environ)
        child_env.update(provider_env)
        child_env["PYTHONPATH"] = os.pathsep.join(
            value for value in (str(repo), child_env.get("PYTHONPATH", "")) if value
        )
        child_env["LEANFLOW_HOME"] = str(project / ".leanflow-home")
        child_env.setdefault("LEANFLOW_NATIVE_PARALLEL_AGENTS", "1")
        if provider_name() == "openai" and provider == "custom":
            # LeanFlow's custom route defaults to Chat Completions. OpenAI
            # reasoning models require function tools + reasoning effort on
            # Responses, which LeanFlow already implements as codex_responses.
            child_env.setdefault("VCG_LEANFLOW_API_MODE", "codex_responses")
        usage_path = project / "benchmark-usage.jsonl"
        child_env["VCG_LEANFLOW_USAGE_PATH"] = str(usage_path)
        command = [
            sys.executable,
            str(Path(__file__).with_name("leanflow_metered.py")),
            "leanflow_cli.main",
            "workflow",
            "--provider",
            provider,
            "formalize",
            source.relative_to(project).as_posix(),
            "--model",
            model,
            "--no-parallel",
            "--prompt",
            formalization_prompt(),
        ]
        try:
            completed = subprocess.run(
                command,
                cwd=project,
                env=child_env,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return {"output": "", "error": "LeanFlow timeout", "metadata": {
                "model": model, "usage": summarize_usage(usage_path, model)}}
        usage = summarize_usage(usage_path, model)
        output, generated_files = collect_generated_lean(project, before)
        if completed.returncode != 0:
            detail = (completed.stderr or completed.stdout).strip()[-4000:]
            return {"output": "", "error": f"LeanFlow exited {completed.returncode}: {detail}",
                    "metadata": {"model": model, "usage": usage}}
        if not output:
            return {"output": "", "error": "LeanFlow completed without generating or changing a Lean source file",
                    "metadata": {"model": model, "usage": usage}}
        return {
            "output": output,
            "metadata": {
                "usage": usage,
                "adapter": ADAPTER_VERSION,
                "method": "leanflow-upstream-document-specgen",
                "provider": provider,
                "model": model,
                "api_mode": child_env.get("VCG_LEANFLOW_API_MODE", "upstream-default"),
                "upstream_commit": revision,
                "expected_upstream_commit": UPSTREAM_COMMIT,
                "generated_files": generated_files,
                "upstream_returncode": completed.returncode,
                "upstream_stdout_tail": completed.stdout[-4000:],
                "upstream_stderr_tail": completed.stderr[-4000:],
            },
        }


def main() -> int:
    try:
        task = validate_task(json.load(sys.stdin))
        print(json.dumps(run(task)))
        return 0
    except Exception as exc:
        return emit_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
