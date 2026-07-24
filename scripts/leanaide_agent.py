#!/usr/bin/env python3
"""LeanAide autoformalization adapter for the benchmark agent protocol.

The benchmark writes one ``SpecGenTask`` JSON object to stdin. This adapter
forwards the task's natural-language input to a running LeanAide HTTP server
and emits the normal benchmark ``AgentOutput`` JSON shape on stdout.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Any


DEFAULT_URL = "http://127.0.0.1:7654"
DEFAULT_TASK = "translate_def"
DEFAULT_THEOREM_NAME = "problem_spec"
DEFAULT_PROMPT_STYLE = "endpoint_specific_v2"


def _env(name: str, default: str) -> str:
    value = os.environ.get(name, "").strip()
    return value or default


def validate_benchmark_task(task: dict[str, Any]) -> None:
    """Reject malformed or non-Lean tasks before calling the paid service."""
    backend = str(task.get("backend", "")).strip().lower()
    language = str(task.get("language", "")).strip().lower()
    if backend and backend != "lean":
        raise ValueError(f"LeanAide agent requires backend='lean', got {backend!r}")
    if language and language not in {"lean", "lean4"}:
        raise ValueError(f"LeanAide agent requires Lean input, got {language!r}")
    if not str(task.get("input", "")).strip():
        raise ValueError("benchmark task has empty input")


def _legacy_leanaide_statement(task: dict[str, Any]) -> str:
    """Return the original endpoint-agnostic prompt for controlled comparisons."""
    source = str(task.get("input", "")).strip()
    return (
        "Formalize the following behavioral program specification in Lean 4. "
        "Treat the described function as an opaque function argument named `impl`; "
        "do not implement the function and do not prove anything. State a proposition "
        "relating `impl`, its inputs, and its returned result, including the behavior "
        "described in the documentation. Use Mathlib-valid Lean syntax; translate "
        "source-language `float` values to `Rat`, and access list elements with "
        "`List.get!` rather than bracket indexing. Write absolute values as `abs (x)` "
        "rather than vertical-bar notation. The eventual declaration will be named "
        "`problem_spec` and may use `by sorry` as its body.\n\n"
        f"Program description:\n{source}"
    )


def to_leanaide_statement(task: dict[str, Any], api_task: str) -> str:
    """Reframe a SpecGen row for the selected LeanAide translation endpoint.

    Dataset inputs often look like source-language function declarations. Sending
    those verbatim encourages LeanAide to translate the implementation's type (or
    implementation) instead of its behavioral specification. This instruction
    keeps the implementation opaque and asks for the relation the benchmark
    actually evaluates, without revealing the reference formalization.
    """
    prompt_style = _env("LEANAIDE_PROMPT_STYLE", DEFAULT_PROMPT_STYLE)
    if prompt_style == "legacy_v1":
        return _legacy_leanaide_statement(task)
    if prompt_style != DEFAULT_PROMPT_STYLE:
        raise ValueError(f"unsupported LeanAide prompt style: {prompt_style}")

    source = str(task.get("input", "")).strip()
    common = (
        "Formalize the following behavioral program specification using Mathlib-valid "
        "Lean 4 syntax. "
        "Treat the described function as an opaque function argument named `impl`; "
        "do not implement it. State a proposition "
        "relating `impl`, its inputs, and its returned result, including the behavior "
        "described in the documentation. Translate source-language `float` values to "
        "`Rat`, integers to `Int` unless the documentation requires naturals, booleans "
        "to `Bool`, tuples to products, and optional values to `Option`. Prefer total "
        "list operations; when indexed access is necessary, use the optional lookup "
        "`xs[i]?` or `List.get?`, not `List.get!` or an unproved `xs[i]`. Write "
        "absolute values as `abs (x)` rather than vertical-bar notation. "
    )
    if api_task == "translate_def":
        endpoint_instruction = (
            "Return exactly one definition named `problem_spec`, with explicit binders "
            "for `impl` and the described inputs and with result type `Prop`. Its body "
            "must express the behavioral specification. Do not return a theorem, a "
            "proof, an implementation of `impl`, imports, commentary, or a Markdown "
            "code fence."
        )
    elif api_task in {"translate_thm", "translate_thm_detailed"}:
        endpoint_instruction = (
            "Return a proposition suitable as the type of a theorem named "
            "`problem_spec`, with explicit binders for `impl` and the described inputs. "
            "Do not prove it, implement `impl`, include imports or commentary, or wrap "
            "the Lean code in a Markdown code fence."
        )
    else:
        raise ValueError(f"unsupported LeanAide API task: {api_task}")
    return f"{common}{endpoint_instruction}\n\nProgram description:\n{source}"


def build_request(task: dict[str, Any]) -> dict[str, Any]:
    """Convert one benchmark task into the selected LeanAide API request."""
    api_task = _env("LEANAIDE_API_TASK", DEFAULT_TASK)
    text = to_leanaide_statement(task, api_task)
    if api_task == "translate_thm_detailed":
        request: dict[str, Any] = {
            "task": api_task,
            "theorem_text": text,
            "greedy": _env("LEANAIDE_GREEDY", "true").lower() not in {"0", "false", "no"},
            "fallback": _env("LEANAIDE_FALLBACK", "false").lower() in {"1", "true", "yes"},
        }
        # A fixed benchmark-facing name avoids a second model call merely to
        # invent a theorem name and matches the reference artifact convention.
        theorem_name = _env("LEANAIDE_THEOREM_NAME", DEFAULT_THEOREM_NAME)
        if theorem_name:
            request["theorem_name"] = theorem_name
        return request
    if api_task == "translate_thm":
        return {
            "task": api_task,
            "theorem_text": text,
            "greedy": _env("LEANAIDE_GREEDY", "true").lower() not in {"0", "false", "no"},
            "fallback": _env("LEANAIDE_FALLBACK", "false").lower() in {"1", "true", "yes"},
        }
    if api_task == "translate_def":
        return {
            "task": api_task,
            "definition_text": text,
            "fallback": _env("LEANAIDE_FALLBACK", "false").lower() in {"1", "true", "yes"},
        }
    raise ValueError(f"unsupported LeanAide API task: {api_task}")


def call_leanaide(request_payload: dict[str, Any]) -> dict[str, Any]:
    """POST one request to LeanAide and return its JSON object response."""
    data = json.dumps(request_payload).encode("utf-8")
    request = urllib.request.Request(
        _env("LEANAIDE_URL", DEFAULT_URL),
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    # A cold LeanAide process can spend several minutes loading Mathlib before
    # it services its first request. Warm translations are much faster.
    timeout = float(_env("LEANAIDE_HTTP_TIMEOUT_SEC", "900"))
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"LeanAide HTTP {exc.code}: {body}") from exc
    if not isinstance(payload, dict):
        raise TypeError("LeanAide response must be a JSON object")
    return payload


def extract_output(payload: dict[str, Any], api_task: str) -> str:
    """Extract a complete Lean declaration from a successful response."""
    result = str(payload.get("result", ""))
    if result != "success":
        # The definition endpoint can return the model's complete candidate as
        # an `unparsed` result. Preserve that exact candidate for the benchmark's
        # own Lean checker instead of silently replacing or repairing it.
        if api_task == "translate_def":
            outputs = payload.get("outputs")
            if isinstance(outputs, list):
                for item in outputs:
                    if isinstance(item, dict) and isinstance(item.get("unparsed"), dict):
                        candidate = item["unparsed"].get("text")
                        if isinstance(candidate, str) and candidate.strip():
                            return candidate.strip()
        detail = payload.get("error") or payload.get("outputs") or payload.get("errors") or result
        raise RuntimeError(f"LeanAide translation failed: {detail}")
    if api_task == "translate_thm_detailed":
        field = "theorem_statement"
    elif api_task == "translate_thm":
        field = "theorem_code"
    elif api_task == "translate_def":
        field = "definition_code"
    else:
        raise ValueError(f"unsupported LeanAide API task: {api_task}")
    output = payload.get(field)
    if not isinstance(output, str) or not output.strip():
        raise RuntimeError(f"LeanAide success response has no {field}")
    return output.strip()


def main() -> int:
    """Read a benchmark task from stdin and emit one agent result."""
    try:
        benchmark_task = json.load(sys.stdin)
        if not isinstance(benchmark_task, dict):
            raise TypeError("benchmark task must be a JSON object")
        validate_benchmark_task(benchmark_task)
        request_payload = build_request(benchmark_task)
        response_payload = call_leanaide(request_payload)
        api_task = str(request_payload["task"])
        output = extract_output(response_payload, api_task)
        metadata = {
            "agent": "leanaide",
            "api_task": api_task,
            "endpoint": _env("LEANAIDE_URL", DEFAULT_URL),
            "leanaide_result": response_payload.get("result"),
            "statement_only": True,
            "proof_generation_requested": False,
            "input_adapter": "opaque_impl_behavioral_spec_v1",
            "prompt_style": _env("LEANAIDE_PROMPT_STYLE", DEFAULT_PROMPT_STYLE),
            "unparsed_passthrough": response_payload.get("result") != "success",
        }
        for key in ("theorem_name", "proved", "definitions_used", "definitions_in_proof"):
            if key in response_payload:
                metadata[key] = response_payload[key]
        print(json.dumps({"output": output, "raw_output": json.dumps(response_payload), "metadata": metadata}))
        return 0
    except Exception as exc:
        print(json.dumps({"output": "", "error": str(exc)}))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
