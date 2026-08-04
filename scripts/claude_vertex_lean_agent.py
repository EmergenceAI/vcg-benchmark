#!/usr/bin/env python3
"""One-pass Claude-on-Vertex baseline agent for Lean SpecGen and ProofGen.

The benchmark sends one task JSON on stdin. This script sends the natural
language `input` to Claude via Vertex AI and prints JSON with an `output` field.
It intentionally performs no retries, no formatting, no linting, and no local
Lean checking before returning.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from typing import Any


SYSTEM_PROMPT = """You are a Lean 4 formal specification generator.

Convert the user's programming task or informal problem statement into a Lean 4
formal specification artifact.

Hard requirements:
- Output Lean 4 source code only.
- Do not wrap the answer in Markdown fences.
- Do not include prose, explanations, or commentary outside Lean comments.
- Prefer a compact `def problem_spec` artifact when the task asks for a program
  specification rather than a proof bundle.
- If the prompt includes a Python-like function signature, translate it into a
  Lean `impl` function type and explicit input binders, for example:
  `def problem_spec (impl : Nat → Nat) (x : Nat) := ...`
- If the task states a function name, argument names, return type, constraints,
  or important helper concepts, preserve that vocabulary in Lean names where
  possible.
- Express preconditions, postconditions, termination/existence, and return-value
  correctness as propositions.
- Include helper definitions only when they are needed to state the
  specification clearly.
- Avoid importing Mathlib unless the task explicitly needs Mathlib-specific
  symbols. Prefer Lean core and Std-compatible definitions.
- `sorry` or `admit` are acceptable in theorem/lemma proof bodies for SpecGen.
  They are placeholders for proof obligations, not a failure of specification
  generation. Still avoid using `axiom` or `opaque` to hide missing definitions
  unless the task genuinely requires an uninterpreted concept.
- If a theorem-style artifact is more natural, state theorem declarations with
  precise hypotheses and conclusions, but do not include fake proof terms.

Return only the Lean source artifact."""


USER_TEMPLATE = """Natural-language or informal task:

{input}

Generate the complete Lean 4 formal specification artifact."""

PROOFGEN_SYSTEM_PROMPT = """You are a Lean 4 proof generator.

Complete the target theorem in the Lean source supplied by the user.

Hard requirements:
- Output Lean 4 source code only.
- Do not wrap the answer in Markdown fences.
- Do not include prose or explanations outside Lean comments.
- Preserve the supplied theorem statement and repository context exactly.
- Prefer returning only the proof completion, beginning with `by`.
- You may introduce helper lemmas when useful. If you do, emit the helper
  declarations first and then the target's final proof beginning with `by` at
  column zero.
- Never use `sorry`, `admit`, `axiom`, `opaque`, `unsafe`, or any mechanism
  that bypasses proof checking.
- The result must elaborate and close every goal in Lean 4.

Return only the Lean proof completion or complete Lean source artifact."""


PROOFGEN_USER_TEMPLATE = """Lean 4 theorem context:

{input}

Generate a complete proof for the final target theorem."""


def _clean_model(value: str) -> str:
    """Remove accidental terminal control suffixes from model env values."""
    value = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", value)
    return value.replace("[1m]", "").strip()


def _env(name: str, default: str = "") -> str:
    value = os.environ.get(name, "").strip()
    return value or default


def validate_benchmark_task(task: dict[str, Any]) -> None:
    """Reject malformed or non-Lean tasks before calling Vertex AI."""
    backend = str(task.get("backend", "")).strip().lower()
    language = str(task.get("language", "")).strip().lower()
    if backend and backend != "lean":
        raise ValueError(f"Lean Claude agent requires backend='lean', got {backend!r}")
    if language and language not in {"lean", "lean4"}:
        raise ValueError(f"Lean Claude agent requires Lean input, got {language!r}")
    if not str(task.get("input", "")).strip():
        raise ValueError("benchmark task has empty input")


def access_token() -> str:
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


def vertex_config() -> tuple[str, str, str]:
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
        _env("ANTHROPIC_DEFAULT_SONNET_MODEL")
        or _env("CLAUDE_VERTEX_MODEL")
        or "claude-sonnet-4-5"
    )
    return project, location, model


def call_claude_response(
    task_input: str, *, stage: str = "specgen", max_tokens: int | None = None
) -> dict[str, Any]:
    """Call Claude through Vertex rawPredict and return text plus usage metadata."""
    project, location, model = vertex_config()
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/"
        f"projects/{project}/locations/{location}/publishers/anthropic/"
        f"models/{model}:rawPredict"
    )
    payload = {
        "anthropic_version": "vertex-2023-10-16",
        "max_tokens": max_tokens or int(_env("CLAUDE_VERTEX_MAX_TOKENS", "4096")),
        "temperature": float(_env("CLAUDE_VERTEX_TEMPERATURE", "0")),
        "system": PROOFGEN_SYSTEM_PROMPT if stage == "proofgen" else SYSTEM_PROMPT,
        "messages": [
            {
                "role": "user",
                "content": (
                    PROOFGEN_USER_TEMPLATE if stage == "proofgen" else USER_TEMPLATE
                ).format(input=task_input),
            }
        ],
    }
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {access_token()}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(
            request, timeout=float(_env("CLAUDE_VERTEX_TIMEOUT_SEC", "120"))
        ) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        retry_after = exc.headers.get("Retry-After", "") if exc.headers else ""
        suffix = f" retry_after_sec={retry_after}" if retry_after else ""
        raise RuntimeError(f"Vertex HTTP {exc.code}:{suffix} {body}") from exc

    chunks = result.get("content", [])
    texts = [chunk.get("text", "") for chunk in chunks if isinstance(chunk, dict)]
    return {
        "text": "\n".join(texts).strip(),
        "usage": result.get("usage", {}),
        "stop_reason": result.get("stop_reason"),
        "raw_provider_response": result,
    }


def call_claude(task_input: str, *, stage: str = "specgen") -> str:
    """Compatibility wrapper returning only generated text."""
    return str(call_claude_response(task_input, stage=stage)["text"])


def main() -> int:
    """Read one benchmark task from stdin and emit one agent result JSON."""
    try:
        task = json.load(sys.stdin)
        if not isinstance(task, dict):
            raise TypeError("benchmark task must be a JSON object")
        validate_benchmark_task(task)
        stage = str(task.get("stage", "specgen")).strip().lower()
        if stage not in {"specgen", "proofgen"}:
            raise ValueError(f"unsupported benchmark stage {stage!r}")
        metadata = task.get("metadata")
        requested_budget = (
            metadata.get("_generation_max_tokens")
            if isinstance(metadata, dict)
            else None
        )
        response = call_claude_response(
            str(task.get("input", "")),
            stage=stage,
            max_tokens=int(requested_budget) if requested_budget else None,
        )
        output = str(response["text"])
        if not output:
            raise RuntimeError("Vertex returned an empty artifact")
        print(
            json.dumps(
                {
                    "output": output,
                    "raw_output": json.dumps(response["raw_provider_response"]),
                    "metadata": {
                        "provider": "vertex-ai",
                        "model": vertex_config()[2],
                        "mode": f"one-pass-no-tools-lean-{stage}",
                        "usage": response["usage"],
                        "stop_reason": response["stop_reason"],
                        "max_tokens": int(requested_budget) if requested_budget else int(
                            _env("CLAUDE_VERTEX_MAX_TOKENS", "4096")
                        ),
                    },
                }
            )
        )
        return 0
    except Exception as exc:
        print(json.dumps({"output": "", "error": str(exc)}))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
