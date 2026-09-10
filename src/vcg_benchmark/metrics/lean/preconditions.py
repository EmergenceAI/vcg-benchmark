"""Finite required-input coverage for explicitly separated VERINA preconditions."""

from pathlib import Path
import re
import textwrap
from typing import Any

from ...lean import analyze_lean, strip_markdown_fence
from ...tasks import EvalTask
from .verina import _lean_literal, _parse_jsonish


def evaluate_precondition_recall(
    task: EvalTask, prediction: str, *, lean_workspace: Path | None, timeout_sec: float
) -> tuple[float | None, dict[str, Any]]:
    """Measure acceptance of required inputs; unsupported encodings remain unknown."""
    def unavailable(reason: str, raw: dict[str, Any] | None = None) -> tuple[None, dict[str, Any]]:
        return None, {"available": False, "reason": reason, "raw": raw or {}}

    if task.source_dataset != "sunblaze-ucb/verina":
        return unavailable("unsupported_precondition_dataset")
    artifact = strip_markdown_fence(prediction).replace("\r\n", "\n").strip()
    precondition, separator, _ = artifact.partition("\n\n")
    if not separator or re.match(r"\s*(?:def|import|noncomputable|theorem)\b", artifact):
        return unavailable("explicit_precondition_postcondition_pair_required")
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
        lines = ["import Mathlib", f"def candidatePre {binders} : Prop :=", textwrap.indent(precondition, "  ")]
        for raw_input in inputs:
            parsed = _parse_jsonish(raw_input)
            args = " ".join(_lean_literal(parsed[name], kind) for name, kind in zip(names, types))
            lines.append(
                f'#eval "VCG_PRE:" ++ toString '
                f'(@decide (candidatePre {args}) (by unfold candidatePre; infer_instance))'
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
    accepted = values.count("true")
    return round(accepted / len(values), 6), {
        "available": True, "reason": "", "raw": {
            "evidence_kind": "finite_required_input_tests",
            "scope": "bundled_required_inputs_only",
            "required_input_count": len(values), "accepted_input_count": accepted,
            "rejected_input_indices": [i for i, value in enumerate(values) if value == "false"],
        },
    }
