"""Finite required-input coverage for explicitly separated VERINA preconditions."""

from pathlib import Path
import re
import textwrap
from typing import Any

from ...lean import analyze_lean, strip_markdown_fence
from ...tasks import EvalTask
from .verina import _lean_literal, _parse_jsonish
from .contracts import extract_contract, ContractError, LEAN_HELPER


def evaluate_precondition_recall(
    task: EvalTask, prediction: str, *, lean_workspace: Path | None, timeout_sec: float,
    lean_import: str = "Mathlib",
) -> tuple[float | None, dict[str, Any]]:
    """Measure acceptance of required inputs; unsupported encodings remain unknown."""
    def unavailable(reason: str, raw: dict[str, Any] | None = None) -> tuple[None, dict[str, Any]]:
        return None, {"available": False, "reason": reason, "raw": raw or {}}

    if task.source_dataset != "sunblaze-ucb/verina":
        return unavailable("unsupported_precondition_dataset")
    try:
        signature = task.metadata["signature"]["parameters"]
        names, types = signature["param_name"], signature["param_type"]
        inputs = task.metadata["tests"]["input"]
        if not isinstance(names, list) or not isinstance(types, list) or len(names) != len(types):
            return unavailable("invalid_precondition_signature")
        if (
            not all(isinstance(name, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*", name) for name in names)
            or len(set(names)) != len(names)
            or not all(isinstance(kind, str) and kind.strip() for kind in types)
        ):
            return unavailable("invalid_precondition_signature")
        if not isinstance(inputs, list) or not inputs:
            return unavailable("missing_required_input_tests")
        binders = " ".join(f"({name} : {kind})" for name, kind in zip(names, types))
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*", lean_import):
            raise ValueError("lean_import must be a module name")
        contract = extract_contract(prediction, names, types, task.metadata["signature"]["return_type"])
        lines = [f"import {lean_import}", contract.pre_source(binders), LEAN_HELPER]
        instance = "by dsimp [" + ", ".join(["candidatePre", *contract.definitions]) + "]; vcg_decidable"
        for raw_input in inputs:
            parsed = _parse_jsonish(raw_input)
            args = " ".join(_lean_literal(parsed[name], kind) for name, kind in zip(names, types))
            lines.append(
                f'#eval "VCG_PRE:" ++ toString '
                f'(@decide (candidatePre {args}) ({instance}))'
            )
    except (KeyError, TypeError, ValueError) as exc:
        return unavailable(f"invalid_required_input_metadata:{exc}")
    analysis = analyze_lean("\n".join(lines) + "\n", role="prediction",
                            lean_workspace=lean_workspace, timeout_sec=timeout_sec)
    if analysis.compile_ok is None:
        return unavailable(analysis.skipped_reason)
    diagnostic_text = "\n".join(d.message for d in analysis.diagnostics)
    if not analysis.compile_ok:
        return unavailable("precondition_evaluation_failed", {
            "exit_code": analysis.exit_code,
            "diagnostic_tail": diagnostic_text[-2000:],
        })
    values = re.findall(r'^"VCG_PRE:(true|false)"\s*$', diagnostic_text, re.MULTILINE)
    if len(values) != len(inputs):
        return unavailable("incomplete_precondition_results")
    eligibility = {"status": "unknown", "reason": "reference_precondition_not_identifiable"}
    try:
        reference = extract_contract(task.reference, names, types, task.metadata["signature"]["return_type"])
        ref_lines = [f"import {lean_import}", reference.pre_source(binders), LEAN_HELPER]
        ref_instance = "by dsimp [" + ", ".join(["candidatePre", *reference.definitions]) + "]; vcg_decidable"
        for raw_input in inputs:
            parsed = _parse_jsonish(raw_input)
            args = " ".join(_lean_literal(parsed[name], kind) for name, kind in zip(names, types))
            ref_lines.append(f'#eval "VCG_REF:" ++ toString (@decide (candidatePre {args}) ({ref_instance}))')
        reference_analysis = analyze_lean("\n".join(ref_lines) + "\n", role="reference",
            lean_workspace=lean_workspace, timeout_sec=timeout_sec)
        ref_text = "\n".join(d.message for d in reference_analysis.diagnostics)
        ref_values = re.findall(r'^"VCG_REF:(true|false)"\s*$', ref_text, re.MULTILINE)
        if reference_analysis.compile_ok and len(ref_values) == len(inputs):
            invalid = [i for i, v in enumerate(ref_values) if v == "false"]
            eligibility = {"status": "inconsistent" if invalid else "validated", "invalid_input_indices": invalid}
            if invalid:
                return unavailable("reference_input_inconsistency", {"reference_input_eligibility": eligibility})
        else:
            eligibility = {"status": "unknown", "reason": "reference_precondition_execution_unavailable", "diagnostics": ref_text[-2000:]}
    except (ContractError, KeyError, TypeError, ValueError) as exc:
        eligibility["reason"] = str(exc)
    accepted = values.count("true")
    return round(accepted / len(values), 6), {
        "available": True, "reason": "", "raw": {
            "evidence_kind": "finite_required_input_tests",
            "scope": "bundled_required_inputs_only",
            "lean_import": lean_import,
            "extraction": contract.evidence(),
            "reference_input_eligibility": eligibility,
            "required_input_count": len(values), "accepted_input_count": accepted,
            "rejected_input_indices": [i for i, value in enumerate(values) if value == "false"],
        },
    }
