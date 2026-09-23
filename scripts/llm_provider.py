"""Shared OpenAI/default and retained Claude-on-Vertex model transport."""

from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from typing import Any


DEFAULT_PROVIDER = "openai"
DEFAULT_OPENAI_MODEL = "gpt-5.6"


def env(name: str, default: str = "") -> str:
    return os.environ.get(name, "").strip() or default


def clean_model(value: str) -> str:
    value = re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", value)
    return value.replace("[1m]", "").strip()


def provider_name() -> str:
    provider = env("VCG_LLM_PROVIDER", DEFAULT_PROVIDER).lower().replace("-", "_")
    if provider not in {"openai", "claude_vertex"}:
        raise ValueError("VCG_LLM_PROVIDER must be 'openai' or 'claude_vertex'")
    return provider


def openai_config() -> tuple[str, str]:
    return (
        env("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
        clean_model(env("OPENAI_MODEL", DEFAULT_OPENAI_MODEL)),
    )


def openai_api_key() -> str:
    key = env("OPENAI_API_KEY")
    if not key:
        raise RuntimeError(
            "OPENAI_API_KEY is not set; export it in the process environment "
            "or select VCG_LLM_PROVIDER=claude_vertex"
        )
    return key


def vertex_config() -> tuple[str, str, str]:
    project = env("ANTHROPIC_VERTEX_PROJECT_ID") or env("GOOGLE_CLOUD_PROJECT")
    project = project or env("GCLOUD_PROJECT") or "aip-claude-code-dev"
    location = (
        env("VCG_CLAUDE_VERTEX_REGION")
        or env("ANTHROPIC_VERTEX_REGION")
        or env("ANTHROPIC_VERTEX_LOCATION")
        or env("GOOGLE_CLOUD_LOCATION")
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


def vertex_access_token() -> str:
    token = env("GOOGLE_OAUTH_ACCESS_TOKEN")
    if token:
        return token
    proc = subprocess.run(
        ["gcloud", "auth", "print-access-token"], text=True, capture_output=True,
        check=False, timeout=30,
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout).strip())
    return proc.stdout.strip()


def _request(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: float) -> dict[str, Any]:
    request = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        retry_after = exc.headers.get("Retry-After", "") if exc.headers else ""
        suffix = f" retry_after_sec={retry_after}" if retry_after else ""
        raise RuntimeError(f"model API HTTP {exc.code}:{suffix} {body}") from exc
    if not isinstance(result, dict):
        raise TypeError("model API response must be a JSON object")
    return result


def call_openai_messages(
    messages: list[dict[str, str]], *, max_tokens: int,
    temperature: float | None = None, stop_sequences: list[str] | None = None,
    text_format: dict[str, Any] | None = None,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    """Call the OpenAI Responses API while preserving an upstream conversation."""
    base_url, model = openai_config()
    systems = [str(m.get("content", "")) for m in messages if m.get("role") == "system"]
    turns = [
        {"role": m["role"], "content": str(m.get("content", ""))}
        for m in messages if m.get("role") in {"user", "assistant"}
    ]
    payload: dict[str, Any] = {
        "model": model,
        "input": turns,
        "max_output_tokens": max_tokens,
    }
    if systems:
        payload["instructions"] = "\n\n".join(systems)
    if text_format is not None:
        payload["text"] = {"format": text_format}
    reasoning_effort = env("OPENAI_REASONING_EFFORT", "medium")
    if reasoning_effort:
        payload["reasoning"] = {"effort": reasoning_effort}
    # Current reasoning models do not expose arbitrary sampling temperature.
    # Preserve it in caller metadata, but only send it when explicitly enabled
    # for a compatible model or endpoint.
    if temperature is not None and env("OPENAI_SEND_TEMPERATURE", "0") == "1":
        payload["temperature"] = temperature
    result = _request(
        f"{base_url}/responses", payload,
        {"Authorization": f"Bearer {openai_api_key()}", "Content-Type": "application/json"},
        float(env("OPENAI_TIMEOUT_SEC", "180")),
    )
    text_parts = []
    for item in result.get("output", []):
        if not isinstance(item, dict) or item.get("type") != "message":
            continue
        for content in item.get("content", []):
            if isinstance(content, dict) and content.get("type") == "output_text":
                text_parts.append(str(content.get("text", "")))
    text = "\n".join(text_parts).strip()
    for stop in stop_sequences or []:
        if stop in text:
            text = text.split(stop, 1)[0] + stop
            break
    return text, dict(result.get("usage", {})), result


def call_vertex_messages(
    messages: list[dict[str, str]], *, max_tokens: int,
    temperature: float, stop_sequences: list[str] | None = None,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    project, location, model = vertex_config()
    systems = [str(m.get("content", "")) for m in messages if m.get("role") == "system"]
    turns = [
        {"role": m["role"], "content": str(m.get("content", ""))}
        for m in messages if m.get("role") in {"user", "assistant"}
    ]
    payload: dict[str, Any] = {
        "anthropic_version": "vertex-2023-10-16", "max_tokens": max_tokens,
        "temperature": temperature, "messages": turns,
    }
    if systems:
        payload["system"] = "\n\n".join(systems)
    if stop_sequences:
        payload["stop_sequences"] = stop_sequences
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/projects/{project}/"
        f"locations/{location}/publishers/anthropic/models/{model}:rawPredict"
    )
    result = _request(
        url, payload,
        {"Authorization": f"Bearer {vertex_access_token()}", "Content-Type": "application/json"},
        float(env("CLAUDE_VERTEX_TIMEOUT_SEC", "120")),
    )
    text = "\n".join(
        str(chunk.get("text", "")) for chunk in result.get("content", [])
        if isinstance(chunk, dict) and chunk.get("type") == "text"
    ).strip()
    return text, dict(result.get("usage", {})), result


def call_model_messages(
    messages: list[dict[str, str]], *, max_tokens: int,
    temperature: float = 0, stop_sequences: list[str] | None = None,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    if provider_name() == "openai":
        return call_openai_messages(
            messages, max_tokens=max_tokens, temperature=temperature,
            stop_sequences=stop_sequences,
        )
    return call_vertex_messages(
        messages, max_tokens=max_tokens, temperature=temperature,
        stop_sequences=stop_sequences,
    )


def model_name() -> str:
    return openai_config()[1] if provider_name() == "openai" else vertex_config()[2]


def provider_metadata_name() -> str:
    return "openai" if provider_name() == "openai" else "vertex-ai"
