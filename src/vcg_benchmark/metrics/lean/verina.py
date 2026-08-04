"""VERINA-style positive/negative testing for generated Lean specifications."""

from __future__ import annotations

import ast
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess
import tempfile
import textwrap
import time
from typing import Any

from ...lean import _lean_command, default_lean_workspace, strip_markdown_fence
from ...tasks import SpecGenTask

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
    detail = {"available": False, "reason": reason, "raw": raw or {}}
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
        return "[" + ", ".join(_lean_literal(item, inner) for item in value) + "]"
    raise ValueError(f"unsupported Lean test type: {type_name}")


def _test_payload(task: SpecGenTask) -> tuple[list[str], list[str], str, str] | None:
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


def _candidate_source(
    prediction: str,
    *,
    binders: str,
    parameter_names: list[str],
    parameter_types: list[str],
    return_type: str,
) -> str:
    """Build an executable predicate from either a body or complete SpecGen declaration."""
    artifact = strip_markdown_fence(prediction).strip()
    artifact = re.sub(r"^\s*import\s+[^\n]+\n?", "", artifact, flags=re.MULTILINE).strip()
    declaration = re.match(
        r"\s*(?:noncomputable\s+)?def\s+([A-Za-z_][A-Za-z0-9_'.]*)\b",
        artifact,
    )
    if declaration:
        renamed = (
            artifact[:declaration.start(1)]
            + "generatedSpec"
            + artifact[declaration.end(1):]
        )
        implementation_binders = " ".join(
            f"(_ : {kind})" for kind in parameter_types
        )
        implementation = (
            f"(fun {implementation_binders} => result)"
            if implementation_binders
            else "result"
        )
        arguments = " ".join(parameter_names)
        application = f"generatedSpec {implementation} {arguments}".strip()
        return (
            f"{renamed}\n\n"
            f"def candidate {binders} (result : {return_type}) : Prop :=\n"
            f"  {application}\n"
        )
    body = _postcondition_body(artifact)
    helpers = ""
    if re.match(r"^(?:noncomputable\s+)?def\s+", body):
        sections = re.split(r"\n\s*\n(?=\S)", body)
        if len(sections) > 1:
            helpers = "\n\n".join(sections[:-1]).strip() + "\n\n"
            body = sections[-1].strip()
    return (
        f"{helpers}"
        f"def candidate {binders} (result : {return_type}) : Prop :=\n"
        f"{textwrap.indent(body, '  ')}\n"
    )


def _failed_candidate_evaluation(
    reason: str, raw: dict[str, Any]
) -> VerinaEvaluation:
    """Score an ill-typed/incompatible generated specification as an evaluated failure."""
    payload = {"evaluation_failure": reason, **raw}
    detail = {"available": True, "reason": "", "raw": payload}
    return VerinaEvaluation(
        0.0,
        0.0,
        0.0,
        "refuted",
        "refuted",
        0.0,
        {
            name: dict(detail)
            for name in (
                "positive_test_recall", "negative_test_rejection",
                "behavioral_balanced_accuracy", "soundness_status",
                "completeness_status", "verina_pass_at_1",
            )
        },
    )


def evaluate_verina_tests(
    task: SpecGenTask,
    prediction: str,
    *,
    lean_workspace: Path | None,
    timeout_sec: float,
) -> VerinaEvaluation:
    """Evaluate all bundled VERINA positive and negative examples in one Lean run."""
    try:
        payload = _test_payload(task)
    except (KeyError, TypeError, ValueError) as exc:
        return _unavailable(f"invalid_verina_test_metadata:{exc}")
    if payload is None:
        return _unavailable("missing_verina_test_metadata")
    positives, negatives, binders, return_type = payload
    if not positives or not negatives:
        return _unavailable("verina_requires_positive_and_negative_tests")

    signature = task.metadata["signature"]
    parameters = signature["parameters"]
    candidate_source = _candidate_source(
        prediction,
        binders=binders,
        parameter_names=[str(name) for name in parameters["param_name"]],
        parameter_types=[str(kind) for kind in parameters["param_type"]],
        return_type=return_type,
    )
    source_lines = ["import Mathlib", "", *candidate_source.rstrip().splitlines(), ""]
    unfold_names = ["candidate"]
    if re.search(r"^\s*def\s+generatedSpec\b", candidate_source, re.MULTILINE):
        unfold_names.append("generatedSpec")
    proof = f"by unfold {' '.join(unfold_names)}; native_decide"
    positive_lines: list[int] = []
    negative_lines: list[int] = []
    for expression in positives:
        positive_lines.append(len(source_lines) + 1)
        source_lines.append(f"example : {expression} := {proof}")
    for expression in negatives:
        negative_lines.append(len(source_lines) + 1)
        source_lines.append(f"example : ¬ ({expression}) := {proof}")
    source = "\n".join(source_lines) + "\n"
    workspace = lean_workspace or default_lean_workspace()
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="vcg-verina-") as tmp:
        path = Path(tmp) / "VerinaEval.lean"
        path.write_text(source, encoding="utf-8")
        command, cwd = _lean_command(path, workspace)
        if not command:
            return _unavailable("lean_not_found")
        # Human-readable stdout is easier to parse than JSON diagnostics here.
        command = [part for part in command if part != "--json"]
        try:
            proc = subprocess.run(
                command, cwd=cwd, text=True, capture_output=True,
                timeout=timeout_sec, check=False,
            )
        except subprocess.TimeoutExpired:
            return _unavailable(f"timeout_after_{timeout_sec:g}_sec")
    elapsed = time.monotonic() - started
    diagnostic_text = proc.stdout + "\n" + proc.stderr
    error_lines = {
        int(match.group(1))
        for match in re.finditer(r"\.lean:(\d+):\d+:\s+error:", diagnostic_text)
    }
    first_case_line = min(positive_lines + negative_lines)
    harness_error = any(line < first_case_line for line in error_lines)
    if proc.returncode and not error_lines:
        return _failed_candidate_evaluation(
            "verina_harness_rejected",
            {"stderr": proc.stderr[-2000:], "stdout": proc.stdout[-2000:]},
        )
    positive_values = [
        not harness_error and line not in error_lines for line in positive_lines
    ]
    # A successful negative example proves rejection, so store False here to
    # preserve the downstream `sum(not value)` convention.
    negative_values = [
        not (not harness_error and line not in error_lines) for line in negative_lines
    ]
    positive_recall = sum(positive_values) / len(positive_values)
    negative_rejection = sum(not value for value in negative_values) / len(negative_values)
    balanced = (positive_recall + negative_rejection) / 2
    soundness = "proved" if negative_rejection == 1 else "refuted"
    completeness = "proved" if positive_recall == 1 else "refuted"
    passed = soundness == completeness == "proved"
    raw = {
        "positive_count": len(positive_values),
        "negative_count": len(negative_values),
        "positive_passed": sum(positive_values),
        "negative_rejected": sum(not value for value in negative_values),
        "elapsed_sec": round(elapsed, 6),
        "harness_error": harness_error,
        "diagnostic_tail": diagnostic_text[-2000:] if proc.returncode else "",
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
