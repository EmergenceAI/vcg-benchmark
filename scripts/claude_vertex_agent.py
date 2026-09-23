#!/usr/bin/env python3
"""One-pass Claude-on-Vertex baseline agent for Dafny SpecGen.

The benchmark sends one task JSON on stdin. This script sends the natural
language `input` to Claude via Vertex AI and prints JSON with an `output` field.
It intentionally performs no retries, no formatting, no linting, and no local
Dafny verification.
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


SYSTEM_PROMPT = """You are a Dafny formal specification generator.

Convert the user's natural-language programming task into a complete Dafny
artifact containing the formal specification for the described method/function.

Hard requirements:
- Output Dafny source code only.
- Do not wrap the answer in Markdown fences.
- Do not include prose, explanations, or commentary outside Dafny comments.
- Include any helper datatypes, predicates, ghost functions, or functions needed
  for the specification to be meaningful and self-contained.
- Include the main method/function signature requested by the task.
- If the task states a method/function name, parameter names, parameter types, or
  return type, copy those exactly. Do not substitute nearby representations
  such as `char` for `int` or arrays for sequences unless the task asks for it.
- Express input assumptions as `requires` clauses.
- Express expected behavior as `ensures` clauses.
- Preserve the task's vocabulary in contract names and helper names when
  possible, because the generated artifact will be compared to a reference
  Dafny specification.
- Use `modifies` and `decreases` clauses when they are part of the natural
  language requirements.
- For SpecGen, method bodies may be skeletal placeholders. It is acceptable to
  leave the implementation body empty or with comments, but the contract should
  be as precise as possible.
- Prefer mathematical, extensional specifications over implementation details.
- Avoid `assume`, `{:axiom}`, and `{:verify false}` unless absolutely necessary
  to define an uninterpreted helper.

Return only the Dafny artifact."""


USER_TEMPLATE = """Natural-language task:

{input}

Generate the complete Dafny formal specification artifact."""


def _clean_model(value: str) -> str:
    """Remove accidental terminal control suffixes from model env values."""
    value = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", value)
    return value.replace("[1m]", "").strip()


def _env(name: str, default: str = "") -> str:
    value = os.environ.get(name, "").strip()
    return value or default


def validate_benchmark_task(task: dict[str, Any]) -> None:
    """Reject malformed or non-Dafny tasks before calling Vertex AI."""
    backend = str(task.get("backend", "")).strip().lower()
    language = str(task.get("language", "")).strip().lower()
    if backend and backend != "dafny":
        raise ValueError(f"Dafny Claude agent requires backend='dafny', got {backend!r}")
    if language and language != "dafny":
        raise ValueError(f"Dafny Claude agent requires Dafny input, got {language!r}")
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
        _env("VCG_CLAUDE_VERTEX_REGION")
        or _env("ANTHROPIC_VERTEX_REGION")
        or _env("ANTHROPIC_VERTEX_LOCATION")
        or _env("GOOGLE_CLOUD_LOCATION")
        or _env("VERTEX_LOCATION")
        or "us-east5"
    )
    # Claude Code may export ``global`` for its own routing layer. Anthropic's
    # Vertex publisher ``rawPredict`` endpoint is regional, so that value
    # produces a misleading HTTP 404 when reused by this direct bridge.
    if location.lower() == "global":
        location = "us-east5"
    model = _clean_model(
        _env("ANTHROPIC_DEFAULT_SONNET_MODEL")
        or _env("CLAUDE_VERTEX_MODEL")
        or "claude-sonnet-4-5"
    )
    return project, location, model


def call_claude_messages(
    messages: list[dict[str, str]],
    *,
    max_tokens: int,
    temperature: float,
    stop_sequences: list[str] | None = None,
) -> tuple[str, dict[str, Any]]:
    """Provider bridge for upstream agents that already construct messages.

    This function deliberately performs no prompting or response parsing. It
    only maps an OpenAI-style message list onto Anthropic's Vertex request.
    """
    project, location, model = vertex_config()
    systems = [
        str(message.get("content", ""))
        for message in messages
        if message.get("role") == "system"
    ]
    turns = [
        {"role": message["role"], "content": str(message.get("content", ""))}
        for message in messages
        if message.get("role") in {"user", "assistant"}
    ]
    payload: dict[str, Any] = {
        "anthropic_version": "vertex-2023-10-16",
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": turns,
    }
    if systems:
        payload["system"] = "\n\n".join(systems)
    if stop_sequences:
        payload["stop_sequences"] = stop_sequences
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/"
        f"projects/{project}/locations/{location}/publishers/anthropic/"
        f"models/{model}:rawPredict"
    )
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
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
        raise RuntimeError(f"Vertex HTTP {exc.code}: {body}") from exc
    chunks = result.get("content", [])
    text = "\n".join(
        str(chunk.get("text", ""))
        for chunk in chunks
        if isinstance(chunk, dict) and chunk.get("type") == "text"
    ).strip()
    return text, dict(result.get("usage", {}))


def call_claude(task_input: str) -> str:
    """Call the configured default provider and return text content."""
    from llm_provider import call_model_messages

    text, _, _ = call_model_messages(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_TEMPLATE.format(input=task_input)},
        ],
        max_tokens=int(_env("OPENAI_MAX_OUTPUT_TOKENS", _env("CLAUDE_VERTEX_MAX_TOKENS", "4096"))),
        temperature=float(_env("OPENAI_TEMPERATURE", _env("CLAUDE_VERTEX_TEMPERATURE", "0"))),
    )
    return text


def main() -> int:
    """Read one benchmark task from stdin and emit one agent result JSON."""
    try:
        task = json.load(sys.stdin)
        if not isinstance(task, dict):
            raise TypeError("benchmark task must be a JSON object")
        validate_benchmark_task(task)
        output = call_claude(str(task.get("input", "")))
        if not output:
            raise RuntimeError("configured model provider returned an empty artifact")
        print(
            json.dumps(
                {
                    "output": output,
                    "metadata": {
                        "provider": __import__("llm_provider").provider_metadata_name(),
                        "model": __import__("llm_provider").model_name(),
                        "mode": "one-pass-no-tools",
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
