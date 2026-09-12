"""VERINA-style positive/negative testing for generated Lean specifications."""

from __future__ import annotations

import ast
from dataclasses import dataclass
import json
from pathlib import Path
import re
import textwrap
import time
from typing import Any

from ...lean import analyze_lean, strip_markdown_fence
from ...tasks import EvalTask
from .contracts import extract_contract, ContractError, LEAN_HELPER

@dataclass(frozen=True)
class VerinaEvaluation:
    positive_test_recall: float | None
    negative_test_rejection: float | None
    balanced_accuracy: float | None
    soundness_status: str
    completeness_status: str
    pass_at_1: float | None
    details: dict[str, dict[str, Any]]


def _unavailable(reason: str, raw: dict[str, Any] | None = None) -> VerinaEvaluation:
    detail = {"available": False, "reason": reason, "raw": {
        "metric_implementation": "lean_post2exe_v1", "execution_coverage": 0.0,
        **(raw or {}),
    }}
    return VerinaEvaluation(
        None, None, None, "unavailable", "unavailable", None,
        {
            name: dict(detail)
            for name in (
                "positive_test_recall", "negative_test_rejection",
                "behavioral_balanced_accuracy", "soundness_status",
                "completeness_status", "verina_pass_at_1",
            )
        },
    )


def _parse_jsonish(value: Any) -> Any:
    if not isinstance(value, str):
        return value
    for parser in (json.loads, ast.literal_eval):
        try:
            return parser(value)
        except (ValueError, SyntaxError, json.JSONDecodeError):
            pass
    raise ValueError(f"unsupported serialized test input: {value!r}")


def _split_type(type_name: str) -> tuple[str, str | None]:
    normalized = type_name.strip()
    match = re.fullmatch(r"(?:List|Array)\s*(?:\((.+)\)|(.+))", normalized)
    if match:
        return normalized.split()[0].split("(")[0], (match.group(1) or match.group(2)).strip()
    return normalized, None


def _lean_literal(value: Any, type_name: str) -> str:
    outer, inner = _split_type(type_name)
    if outer in {"String", "string", "str"}:
        return json.dumps(str(value), ensure_ascii=False)
    if outer in {"Bool", "bool"}:
        if isinstance(value, str):
            value = value.lower() == "true"
        return "true" if bool(value) else "false"
    if outer in {"Nat", "Int", "Integer", "Rat", "Float"}:
        literal = str(value).strip()
        return f"({literal})" if literal.startswith("-") else literal
    if outer in {"List", "Array"} and inner is not None:
        if isinstance(value, str):
            literal = value.strip()
            if outer == "Array" and literal.startswith("#[") and literal.endswith("]"):
                return literal
            if outer == "List" and literal.startswith("[") and literal.endswith("]"):
                return literal
        if not isinstance(value, (list, tuple)):
            raise ValueError(f"expected sequence for {type_name}")
        return ("#[" if outer == "Array" else "[") + ", ".join(_lean_literal(item, inner) for item in value) + "]"
    raise ValueError(f"unsupported Lean test type: {type_name}")


def _test_payload(task: EvalTask) -> tuple[list[str], list[str], str, str] | None:
    signature = task.metadata.get("signature")
    tests = task.metadata.get("tests")
    if not isinstance(signature, dict) or not isinstance(tests, dict):
        return None
    parameters = signature.get("parameters")
    if not isinstance(parameters, dict):
        return None
    names = parameters.get("param_name")
    types = parameters.get("param_type")
    return_type = signature.get("return_type")
    inputs = tests.get("input")
    expected = tests.get("expected")
    unexpected = tests.get("unexpected")
    if not all(isinstance(value, list) for value in (names, types, inputs, expected, unexpected)):
        return None
    if (
        not isinstance(return_type, str)
        or len(names) != len(types)
        or len(inputs) != len(expected)
        or len(inputs) != len(unexpected)
    ):
        return None

    positives: list[str] = []
    negatives: list[str] = []
    binders = " ".join(f"({name} : {kind})" for name, kind in zip(names, types))
    for raw_input, expected_values, unexpected_values in zip(inputs, expected, unexpected):
        parsed = _parse_jsonish(raw_input)
        if not isinstance(parsed, dict):
            raise ValueError("VERINA input must decode to an object")
        args = " ".join(_lean_literal(parsed[name], kind) for name, kind in zip(names, types))
        for result in expected_values:
            positives.append(f"candidate {args} {_lean_literal(result, return_type)}")
        for result in unexpected_values:
            negatives.append(f"candidate {args} {_lean_literal(result, return_type)}")
    return positives, negatives, binders, return_type


def _postcondition_body(prediction: str) -> str:
    """Extract VERINA's postcondition from its `precondition\\n\\npostcondition` format."""
    body = strip_markdown_fence(prediction).strip()
    body = re.sub(r"^(?:\s*import\s+[^\n]+\n)+\s*", "", body)
    precondition, separator, postcondition = body.partition("\n\n")
    return postcondition.strip() if separator else precondition.strip()


def _candidate_source(prediction: str, *, binders: str, parameter_names: list[str],
                      parameter_types: list[str], return_type: str) -> str:
    contract = extract_contract(prediction, parameter_names, parameter_types, return_type)
    return contract.post_source(binders, return_type)


def evaluate_verina_tests(
    task: EvalTask,
    prediction: str,
    *,
    lean_workspace: Path | None,
    timeout_sec: float,
    lean_import: str = "Mathlib",
) -> VerinaEvaluation:
    """Evaluate all bundled VERINA positive and negative examples in one Lean run."""
    def unavailable(reason, raw=None):
        tests = task.metadata.get("tests", {})
        cases = []
        for kind, key in [("positive", "expected"), ("negative", "unexpected")]:
            groups = tests.get(key, []) if isinstance(tests, dict) else []
            if isinstance(groups, list):
                for input_index, outputs in enumerate(groups):
                    if isinstance(outputs, list):
                        cases.extend({"kind": kind, "input_index": input_index, "output_index": i,
                                      "status": "unavailable", "reason": reason} for i, _ in enumerate(outputs))
        return _unavailable(reason, {"case_outcomes": cases, **(raw or {})})
    try:
        payload = _test_payload(task)
    except (KeyError, TypeError, ValueError) as exc:
        return unavailable(f"invalid_verina_test_metadata:{exc}")
    if payload is None:
        return unavailable("missing_verina_test_metadata")
    positives, negatives, binders, return_type = payload
    if not positives or not negatives:
        return unavailable("verina_requires_positive_and_negative_tests")

    signature = task.metadata["signature"]
    parameters = signature["parameters"]
    try:
        contract = extract_contract(prediction, parameters["param_name"], parameters["param_type"], return_type)
    except ContractError as exc:
        return unavailable(str(exc), {"original_candidate": prediction, "stage": "extraction"})
    candidate_source = _candidate_source(
        prediction,
        binders=binders,
        parameter_names=[str(name) for name in parameters["param_name"]],
        parameter_types=[str(kind) for kind in parameters["param_type"]],
        return_type=return_type,
    )
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", lean_import):
        raise ValueError("lean_import must be a module name")
    source_lines = [f"import {lean_import}", "", *candidate_source.rstrip().splitlines(), LEAN_HELPER, ""]
    unfold_names = ["candidate"]
    if re.search(r"^\s*def\s+generatedSpec\b", candidate_source, re.MULTILINE):
        unfold_names.append("generatedSpec")
    # A failed proof is not a counterexample. Evaluate a decidable proposition
    # explicitly; unavailable decidability and elaboration errors stay unknown.
    instance = "by dsimp [" + ", ".join(["candidate", *contract.definitions]) + "]; vcg_decidable"
    if contract.dependent:
        proof = " (by dsimp [" + ", ".join(contract.definitions) + "] <;> decide)"
        positives = [e + proof for e in positives]
        negatives = [e + proof for e in negatives]
    positive_lines: list[int] = []
    negative_lines: list[int] = []
    for expression in positives:
        positive_lines.append(len(source_lines) + 1)
        source_lines.append(f'#eval "VCG_POS:{len(positive_lines)-1}:" ++ toString (@decide ({expression}) ({instance}))')
    for expression in negatives:
        negative_lines.append(len(source_lines) + 1)
        source_lines.append(f'#eval "VCG_NEG:{len(negative_lines)-1}:" ++ toString (@decide (¬ ({expression})) ({instance}))')
    source = "\n".join(source_lines) + "\n"
    started = time.monotonic()
    analysis = analyze_lean(source, role="prediction", lean_workspace=lean_workspace,
                            timeout_sec=timeout_sec)
    if analysis.compile_ok is None:
        return unavailable(analysis.skipped_reason)
    elapsed = time.monotonic() - started
    diagnostic_text = "\n".join(d.message for d in analysis.diagnostics)
    error_lines = {d.line for d in analysis.diagnostics if d.severity == "error" and d.line is not None}
    first_case_line = min(positive_lines + negative_lines)
    harness_error = any(line < first_case_line for line in error_lines)
    if not analysis.compile_ok:
        return unavailable(
            "verina_harness_error" if harness_error else "verina_test_evaluation_error",
            {"harness_error": harness_error, "diagnostic_tail": diagnostic_text[-2000:],
             "extraction": contract.evidence(), "evaluated_source": source,
             "case_outcomes": [{"kind": kind, "index": i, "status": "unavailable"}
                               for kind, cases in [("positive", positives), ("negative", negatives)]
                               for i, _ in enumerate(cases)]},
        )
    def read_values(prefix: str, count: int) -> list[bool] | None:
        matches = re.findall(r'^"VCG_' + prefix + r':(\d+):(true|false)"\s*$', diagnostic_text, re.MULTILINE)
        if len(matches) != count or [int(i) for i, _ in matches] != list(range(count)):
            return None
        return [value == "true" for _, value in matches]
    positive_values = read_values("POS", len(positives))
    rejected_values = read_values("NEG", len(negatives))
    if positive_values is None or rejected_values is None:
        return unavailable("incomplete_verina_test_results", {"diagnostic_tail": diagnostic_text[-2000:]})
    negative_values = [not value for value in rejected_values]
    positive_recall = sum(positive_values) / len(positive_values)
    negative_rejection = sum(not value for value in negative_values) / len(negative_values)
    balanced = (positive_recall + negative_rejection) / 2
    soundness = "proved" if negative_rejection == 1 else "refuted"
    completeness = "proved" if positive_recall == 1 else "refuted"
    passed = soundness == completeness == "proved"
    raw = {
        "evidence_kind": "finite_postcondition_tests",
        "metric_implementation": "lean_post2exe_v1",
        "extraction": contract.evidence(),
        "evaluated_source": source,
        "execution_coverage": 1.0,
        "case_outcomes": [{"kind": "positive", "index": i, "accepted": v, "expression": positives[i]} for i, v in enumerate(positive_values)]
                         + [{"kind": "negative", "index": i, "rejected": v, "expression": negatives[i]} for i, v in enumerate(rejected_values)],
        "scope": "bundled_expected_and_unexpected_outputs_only",
        "precondition_evaluated": contract.dependent,
        "lean_import": lean_import,
        "positive_count": len(positive_values),
        "negative_count": len(negative_values),
        "positive_passed": sum(positive_values),
        "negative_rejected": sum(not value for value in negative_values),
        "failed_positive_indices": [i for i, value in enumerate(positive_values) if not value],
        "failed_negative_indices": [i for i, value in enumerate(negative_values) if value],
        "elapsed_sec": round(elapsed, 6),
        "harness_error": harness_error,
        "diagnostic_tail": diagnostic_text[-2000:] if not analysis.compile_ok else "",
    }
    available = {"available": True, "reason": "", "raw": raw}
    return VerinaEvaluation(
        round(positive_recall, 6),
        round(negative_rejection, 6),
        round(balanced, 6),
        soundness,
        completeness,
        float(passed),
        {
            name: dict(available)
            for name in (
                "positive_test_recall", "negative_test_rejection",
                "behavioral_balanced_accuracy", "soundness_status",
                "completeness_status", "verina_pass_at_1",
            )
        },
    )
