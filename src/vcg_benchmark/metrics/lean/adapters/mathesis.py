"""Adapter for the Mathesis LeanScorer implementation.

Mathesis LeanScorer is optional and depends on a local checkout plus API
configuration. The benchmark should remain runnable without those pieces, so
all setup problems become structured unavailable reasons.
"""

from __future__ import annotations

from contextlib import contextmanager, redirect_stdout
from dataclasses import dataclass
from io import StringIO
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import urllib.error
import urllib.request
from typing import Any, Iterator


@dataclass(frozen=True)
class LeanScorerResult:
    """Normalized result from Mathesis LeanScorer."""

    available: bool
    metrics: dict[str, Any]
    reason: str = ""


def default_mathesis_repo() -> Path | None:
    """Return the local Mathesis checkout if present."""
    env_path = os.environ.get("VCG_MATHESIS_REPO")
    if env_path:
        path = Path(env_path).expanduser()
        return path if path.exists() else None
    path = Path(__file__).resolve().parents[5] / ".external-tools" / "Mathesis"
    return path if (path / "leanscorer.py").is_file() else None


@contextmanager
def _import_context(repo: Path) -> Iterator[None]:
    """Temporarily expose the Mathesis checkout on `sys.path`."""
    old_path = list(sys.path)
    sys.path.insert(0, str(repo))
    try:
        yield
    finally:
        sys.path[:] = old_path


def _clean_model(value: str) -> str:
    """Remove accidental terminal styling fragments from model env values."""
    value = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", value)
    return value.replace("[1m]", "").strip()


def _env(name: str, default: str = "") -> str:
    value = os.environ.get(name, "").strip()
    return value or default


def _vertex_access_token() -> str:
    """Return a Google OAuth access token from env or gcloud."""
    token = _env("GOOGLE_OAUTH_ACCESS_TOKEN")
    if token:
        return token
    proc = subprocess.run(
        ["gcloud", "auth", "print-access-token"],
        text=True,
        capture_output=True,
        check=False,
        timeout=30,
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout).strip())
    return proc.stdout.strip()


def _vertex_config() -> tuple[str, str, str]:
    """Return project, location, and model for Anthropic-on-Vertex."""
    project = _env("ANTHROPIC_VERTEX_PROJECT_ID") or _env("GOOGLE_CLOUD_PROJECT")
    project = project or _env("GCLOUD_PROJECT") or "aip-claude-code-dev"
    location = (
        _env("ANTHROPIC_VERTEX_REGION")
        or _env("ANTHROPIC_VERTEX_LOCATION")
        or _env("GOOGLE_CLOUD_LOCATION")
        or _env("VERTEX_LOCATION")
        or "us-east5"
    )
    model = _clean_model(
        _env("VCG_LEANSCORER_VERTEX_MODEL")
        or _env("ANTHROPIC_DEFAULT_SONNET_MODEL")
        or _env("CLAUDE_VERTEX_MODEL")
        or "claude-sonnet-4-5"
    )
    return project, location, model


def _call_vertex_claude(
    prompt: str, entity_id: str, *, timeout_sec: float | None = None
) -> dict[str, Any]:
    """Call Claude on Vertex using Mathesis LeanScorer's call_api shape."""
    project, location, model = _vertex_config()
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/"
        f"projects/{project}/locations/{location}/publishers/anthropic/"
        f"models/{model}:rawPredict"
    )
    payload = {
        "anthropic_version": "vertex-2023-10-16",
        "max_tokens": int(_env("VCG_LEANSCORER_MAX_TOKENS", _env("CLAUDE_VERTEX_MAX_TOKENS", "4096"))),
        "temperature": float(_env("VCG_LEANSCORER_TEMPERATURE", _env("CLAUDE_VERTEX_TEMPERATURE", "0"))),
        "system": "",
        "messages": [{"role": "user", "content": prompt}],
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {_vertex_access_token()}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(
            request,
            timeout=timeout_sec
            or float(_env("VCG_LEANSCORER_TIMEOUT_SEC", _env("CLAUDE_VERTEX_TIMEOUT_SEC", "120"))),
        ) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return {"error": f"Vertex HTTP {exc.code} for {entity_id}: {body}"}
    chunks = result.get("content", [])
    texts = [chunk.get("text", "") for chunk in chunks if isinstance(chunk, dict)]
    return {"response": "\n".join(texts).strip(), "usage": result.get("usage", {})}


def _leanscorer_provider() -> str:
    """Return an explicitly configured LeanScorer LLM provider."""
    provider = _env("VCG_LEANSCORER_PROVIDER").lower()
    if provider:
        return provider
    if _env("VCG_LEANSCORER_API_KEY") and _env("VCG_LEANSCORER_BASE_URL") and _env("VCG_LEANSCORER_MODEL"):
        return "openai_compatible"
    # Do not infer Vertex from ambient Google/Claude variables. LeanScorer is
    # an LLM judge and must be explicitly enabled for a benchmark run.
    return ""


def repair_judge_box_format(result: dict[str, Any], library: Any) -> dict[str, Any]:
    """Accept equivalent LaTeX wrappers around the same upstream rating labels."""
    text = str(result.get("prompt2_output", ""))
    labels = r"(Perfectly match|Minor inconsistency|Major inconsistency)"
    normalized = re.sub(
        r"\\boxed?\s*\{\s*\\(?:text|mathrm)\s*\{\s*" + labels + r"\s*\}\s*\}",
        lambda m: "\\box{" + m.group(1) + "}", text, flags=re.IGNORECASE,
    )
    normalized = re.sub(
        r"\\boxed\s*\{\s*" + labels + r"\s*\}",
        lambda m: "\\box{" + m.group(1) + "}", normalized, flags=re.IGNORECASE,
    )
    conclusions = library.extract_box_content(normalized)
    if not conclusions or any(value is None for value in conclusions):
        return {**result, "error": "unparsed_judge_ratings"}
    score = library.sugeno_integral(conclusions)
    return {
        **result, "lean_score": score, "pass": score >= 0.6,
        "evaluations": ",".join(conclusions),
        "rating_parse_provenance": {
            "version": "latex-box-wrappers-v1", "format_normalized": normalized != text,
            "upstream_original_score": result.get("lean_score"),
            "upstream_original_evaluations": result.get("evaluations"),
            "scoring_rule": "unmodified Mathesis extract_box_content + sugeno_integral",
        },
    }


def run_mathesis_leanscorer(
    input_text: str, prediction: str, *, timeout_sec: float = 300.0
) -> LeanScorerResult:
    """Run Mathesis LeanScorer when its API configuration is available."""
    repo = default_mathesis_repo()
    if repo is None:
        return LeanScorerResult(False, {}, "missing_mathesis_repository")
    provider = _leanscorer_provider()
    if not provider:
        return LeanScorerResult(False, {}, "missing_leanscorer_api_configuration")
    try:
        with _import_context(repo):
            import leanscorer  # type: ignore[import-not-found]

            if provider == "openai_responses":
                scripts = Path(__file__).resolve().parents[5] / "scripts"
                sys.path.insert(0, str(scripts))
                from llm_provider import call_openai_messages
                api_calls = []
                def call_responses(prompt, entity_id):
                    text, usage, raw = call_openai_messages(
                        [{"role": "user", "content": prompt}],
                        max_tokens=int(_env("VCG_LEANSCORER_MAX_TOKENS", "16384")),
                    )
                    api_calls.append({"entity_id": entity_id, "response": raw})
                    if raw.get("status") != "completed" or not text:
                        return {"error": "incomplete_openai_scorer_response"}
                    return {"response": text, "usage": usage}
                leanscorer.call_api = call_responses
                leanscorer.MODEL_NAME = _env("OPENAI_MODEL", "gpt-5.6")
            elif provider == "openai_compatible":
                api_key = os.environ.get("VCG_LEANSCORER_API_KEY")
                base_url = os.environ.get("VCG_LEANSCORER_BASE_URL")
                model = os.environ.get("VCG_LEANSCORER_MODEL")
                if not (api_key and base_url and model):
                    return LeanScorerResult(False, {}, "missing_leanscorer_api_configuration")
                leanscorer.API_KEY = api_key
                leanscorer.BASE_URL = base_url.rstrip("/")
                leanscorer.MODEL_NAME = model
            elif provider == "vertex_claude":
                leanscorer.MODEL_NAME = _vertex_config()[2]
                leanscorer.call_api = lambda prompt, entity_id: _call_vertex_claude(
                    prompt, entity_id, timeout_sec=timeout_sec / 2
                )
            else:
                return LeanScorerResult(False, {}, f"unsupported_leanscorer_provider:{provider}")
            # The library prints progress information; capture it so benchmark
            # JSON output stays clean and deterministic.
            capture = StringIO()
            with redirect_stdout(capture):
                result = leanscorer.process_question(input_text, prediction)
                if isinstance(result, dict) and not result.get("error") and "prompt2_output" in result:
                    result = repair_judge_box_format(result, leanscorer)
                if provider == "openai_responses" and isinstance(result, dict):
                    result["evaluation_api_provenance"] = {
                        "provider": provider, "requested_model": leanscorer.MODEL_NAME,
                        "reasoning_effort": _env("OPENAI_REASONING_EFFORT", "medium"),
                        "calls": api_calls,
                    }
    except Exception as exc:
        return LeanScorerResult(False, {}, f"leanscorer_library_error:{type(exc).__name__}:{exc}")
    if not isinstance(result, dict):
        return LeanScorerResult(False, {}, "leanscorer_result_not_object")
    if result.get("error"):
        return LeanScorerResult(False, result, str(result.get("error"))[:500])
    score = result.get("lean_score", result.get("score"))
    return LeanScorerResult(True, {"score": score, "raw": result})
