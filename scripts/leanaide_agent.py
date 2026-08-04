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

from vcg_benchmark.leanaide_integration import (
    RENDERER_VERSION,
    candidate_rank,
    concise_recovery_diagnostics,
    recover_candidate,
    render_definition_text,
    response_candidates,
)
from vcg_benchmark.source_normalization import normalize_task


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
        "list operations; when indexed access is necessary, use the guarded optional "
        "lookup syntax `xs[i]?`. Do not use `List.get?`, `List.get!`, or an unproved "
        "`xs[i]`. Write "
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
    prompt_variant = _env("LEANAIDE_PROMPT_VARIANT", "baseline")
    normalized = normalize_task(task, variant=prompt_variant)
    text = (
        render_definition_text(normalized)
        if api_task == "translate_def" and prompt_variant != "baseline"
        else to_leanaide_statement(task, api_task)
    )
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
            raw_text = response.read().decode("utf-8")
            payload = json.loads(raw_text)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        retry_after = exc.headers.get("Retry-After", "") if exc.headers else ""
        suffix = f" retry_after_sec={retry_after}" if retry_after else ""
        raise RuntimeError(f"LeanAide HTTP {exc.code}:{suffix} {body}") from exc
    if not isinstance(payload, dict):
        raise TypeError("LeanAide response must be a JSON object")
    payload["_benchmark_raw_transport_text"] = raw_text
    return payload


def extract_output(
    payload: dict[str, Any],
    api_task: str,
    detail_out: dict[str, Any] | None = None,
) -> str:
    """Extract a complete Lean declaration from a successful response."""
    result = str(payload.get("result", ""))
    if result != "success":
        if api_task == "translate_def":
            for candidate in response_candidates(payload):
                recovered, detail = recover_candidate(candidate["text"])
                if recovered:
                    if detail_out is not None:
                        detail_out.update({
                            **detail,
                            "candidate_index": candidate["index"],
                            "candidate_kind": candidate["kind"],
                            "original_diagnostic": candidate["diagnostic"],
                        })
                    return recovered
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
    output = output.strip()
    if api_task == "translate_def":
        accepted, detail = recover_candidate(output)
        if not accepted:
            if detail_out is not None:
                detail_out.update(detail)
            diagnostics = "; ".join(concise_recovery_diagnostics(detail))
            raise RuntimeError(
                f"LeanAide success response failed benchmark validation: {diagnostics}"
            )
        output = accepted
        if detail_out is not None:
            detail_out.update({**detail, "provider_field": field})
    elif detail_out is not None:
        detail_out.update({"extraction_method": field, "validation": "leanaide_success"})
    return output


def _payloads(response_payload: dict[str, Any] | list[dict[str, Any]]) -> list[dict[str, Any]]:
    return response_payload if isinstance(response_payload, list) else [response_payload]


def _candidate_diversity(payloads: list[dict[str, Any]]) -> tuple[int, int]:
    texts = []
    for payload in payloads:
        for call in payload.get("provider_calls", []):
            if not isinstance(call, dict):
                continue
            for choice in call.get("choices", []):
                if isinstance(choice, dict):
                    message = choice.get("message")
                    if isinstance(message, dict) and isinstance(message.get("content"), str):
                        texts.append(message["content"].strip())
    return len(texts), len(set(texts))


def _aggregate_usage(payloads: list[dict[str, Any]]) -> dict[str, int]:
    usage: dict[str, int] = {}
    for payload in payloads:
        for key, value in payload.get("usage", {}).items():
            if isinstance(value, int):
                usage[key] = usage.get(key, 0) + value
    return usage


def main() -> int:
    """Read a benchmark task from stdin and emit one agent result."""
    response_payload: dict[str, Any] | list[dict[str, Any]] | None = None
    raw_transport_parts: list[str] = []
    recovery_detail: dict[str, Any] = {}
    repair_count = 0
    terminal_status = ""
    try:
        benchmark_task = json.load(sys.stdin)
        if not isinstance(benchmark_task, dict):
            raise TypeError("benchmark task must be a JSON object")
        validate_benchmark_task(benchmark_task)
        request_payload = build_request(benchmark_task)
        response_payload = call_leanaide(request_payload)
        raw_transport_parts = [str(response_payload.pop("_benchmark_raw_transport_text", ""))]
        api_task = str(request_payload["task"])
        try:
            output = extract_output(response_payload, api_task, recovery_detail)
        except RuntimeError as initial_error:
            output = ""
            candidates = response_candidates(response_payload) if api_task == "translate_def" else []
            if api_task == "translate_def" and not candidates:
                successful_candidate = response_payload.get("definition_code")
                if isinstance(successful_candidate, str) and successful_candidate.strip():
                    candidates = [{
                        "index": 0,
                        "kind": "provider_success",
                        "text": successful_candidate,
                        "diagnostic": {"validation_error": str(initial_error)},
                    }]
            ranked = sorted(candidates, key=candidate_rank)
            if ranked:
                rejected = ranked[0]
                _, recovery_detail = recover_candidate(rejected["text"])
                terminal_status = str(recovery_detail.get("status", "extraction_failed"))
                concise_diagnostics = concise_recovery_diagnostics(recovery_detail)
                repair_request = dict(request_payload)
                repair_request["definition_text"] = (
                    f"{request_payload['definition_text']}\n\nRepair this rejected candidate rather "
                    f"than replacing it with an unrelated solution:\n{rejected['text']}\n\n"
                    "Lean/shape diagnostics:\n- " + "\n- ".join(concise_diagnostics)
                )
                repair_count = 1
                repaired_payload = call_leanaide(repair_request)
                raw_transport_parts.append(str(repaired_payload.pop("_benchmark_raw_transport_text", "")))
                response_payload = [response_payload, repaired_payload]
                try:
                    output = extract_output(repaired_payload, api_task, recovery_detail)
                except RuntimeError as repair_error:
                    raise RuntimeError(
                        f"repair_exhausted: {repair_error}"
                    ) from repair_error
            else:
                terminal_status = (
                    "empty_provider_response"
                    if not response_payload.get("outputs")
                    else "extraction_failed"
                )
                raise RuntimeError(f"{terminal_status}: {initial_error}") from initial_error
        if not output.strip():
            raise RuntimeError(f"{terminal_status or 'extraction_failed'}: empty accepted output")
        payloads = _payloads(response_payload)
        final_payload = payloads[-1]
        candidate_count, unique_candidate_count = _candidate_diversity(payloads)
        requested_candidate_count = sum(
            int(payload.get("requested_candidate_count", 0)) for payload in payloads
        ) or int(_env("LEANAIDE_NUM_CANDIDATES", "4"))
        metadata = {
            "agent": "leanaide",
            "api_task": api_task,
            "endpoint": _env("LEANAIDE_URL", DEFAULT_URL),
            "leanaide_result": final_payload.get("result"),
            "statement_only": True,
            "proof_generation_requested": False,
            "input_adapter": "opaque_impl_behavioral_spec_v1",
            "prompt_style": _env("LEANAIDE_PROMPT_STYLE", DEFAULT_PROMPT_STYLE),
            "prompt_variant": _env("LEANAIDE_PROMPT_VARIANT", "baseline"),
            "renderer_version": RENDERER_VERSION,
            "normalization_version": "source-normalization-v1",
            "requested_candidate_count": requested_candidate_count,
            "received_candidate_count": sum(
                int(payload.get("received_candidate_count", 0))
                for payload in payloads
            ),
            "observed_candidate_count": candidate_count,
            "unique_candidate_count": unique_candidate_count,
            "repair_count": repair_count,
            "endpoint_location": _env("ANTHROPIC_VERTEX_REGION", "")
            or _env("ANTHROPIC_VERTEX_LOCATION", "us-east5"),
            "extraction_method": recovery_detail.get("extraction_method", "definition_code"),
            "extraction_offsets": recovery_detail.get("offsets"),
            "recovery_validation": recovery_detail.get("validation"),
        }
        metadata["stop_reason"] = (
            final_payload.get("provider_stop_reasons")
            or final_payload.get("vertex_stop_reason")
            or final_payload.get("finish_reason")
        )
        metadata["usage"] = _aggregate_usage(payloads)
        print(json.dumps({"output": output, "raw_output": "\n".join(raw_transport_parts),
                          "provider_response": response_payload,
                          "metadata": metadata}))
        return 0
    except Exception as exc:
        payloads = _payloads(response_payload) if response_payload is not None else []
        final_payload = payloads[-1] if payloads else {}
        candidate_count, unique_candidate_count = _candidate_diversity(payloads)
        metadata = {
            "agent": "leanaide",
            "repair_count": repair_count,
            "terminal_status": (
                "repair_exhausted" if str(exc).startswith("repair_exhausted:")
                else terminal_status or "integration_error"
            ),
            "recovery_diagnostics": concise_recovery_diagnostics(recovery_detail),
            "observed_candidate_count": candidate_count,
            "unique_candidate_count": unique_candidate_count,
            "usage": _aggregate_usage(payloads),
        }
        print(json.dumps({
            "output": "",
            "raw_output": "\n".join(raw_transport_parts),
            "provider_response": response_payload,
            "metadata": metadata,
            "error": str(exc),
        }))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
