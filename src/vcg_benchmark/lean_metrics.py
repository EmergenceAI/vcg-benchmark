"""Metric computation for Lean SpecGen outputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from .agents import AgentOutput
from .lean import LeanAnalysis, LeanDeclaration, analyze_lean, normalize_atom, normalize_text
from .tasks import SpecGenTask

LEAN_METRIC_NAMES = [
    "agent_error",
    "latency_sec",
    "nonempty_output",
    "no_markdown_or_prose_leakage",
    "reference_compile_ok",
    "prediction_compile_ok",
    "reference_import_ok",
    "prediction_import_ok",
    "raw_exact_match",
    "normalized_exact_match",
    "declaration_precision",
    "declaration_recall",
    "declaration_f1",
    "main_signature_match",
    "reference_uses_sorry_or_admit",
    "prediction_uses_sorry_or_admit",
    "prediction_axiom_count",
    "prediction_noncomputable_count",
    "prediction_bodyless_theorem_count",
]


def no_markdown_or_prose_leakage(text: str) -> bool:
    """Return whether output looks like plain Lean rather than chat prose."""
    stripped = text.strip()
    if stripped.startswith("```") or stripped.endswith("```"):
        return False
    markers = ("Here is", "Here's", "The following", "Explanation:", "Sure,")
    return not any(marker in stripped[:200] for marker in markers)


def precision_recall_f1(expected: set[str], found: set[str]) -> dict[str, float | None]:
    """Return precision/recall/F1, using None when a denominator is absent."""
    precision = None if not found else len(expected & found) / len(found)
    recall = None if not expected else len(expected & found) / len(expected)
    if precision is None or recall is None or precision + recall == 0:
        f1 = None if precision is None or recall is None else 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)
    return {
        "precision": round(precision, 4) if precision is not None else None,
        "recall": round(recall, 4) if recall is not None else None,
        "f1": round(f1, 4) if f1 is not None else None,
    }


def _decl_atoms(declarations: Iterable[LeanDeclaration]) -> set[str]:
    return {f"{decl.kind}:{decl.name}" for decl in declarations}


def _main_signature(declarations: tuple[LeanDeclaration, ...]) -> str | None:
    problem_specs = [decl for decl in declarations if decl.name == "problem_spec"]
    if problem_specs:
        return normalize_atom(problem_specs[0].signature)
    return normalize_atom(declarations[0].signature) if declarations else None


def _tool_comparable(reference: LeanAnalysis, prediction: LeanAnalysis) -> bool:
    return reference.lean_found and prediction.lean_found and reference.compile_ok is True


def compute_lean_metrics(
    task: SpecGenTask,
    output: AgentOutput,
    *,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
) -> dict[str, Any]:
    """Compute the Lean SpecGen metric vector for one output."""
    reference = analyze_lean(
        task.reference,
        role="reference",
        timeout_sec=timeout_sec,
        lean_workspace=lean_workspace,
    )
    prediction = analyze_lean(
        output.output,
        role="prediction",
        timeout_sec=timeout_sec,
        lean_workspace=lean_workspace,
    )
    comparable = _tool_comparable(reference, prediction)
    decl_scores = precision_recall_f1(
        _decl_atoms(reference.declarations), _decl_atoms(prediction.declarations)
    )
    ref_main = _main_signature(reference.declarations)
    pred_main = _main_signature(prediction.declarations)

    metrics: dict[str, Any] = {
        "agent_error": bool(output.error),
        "latency_sec": output.latency_sec,
        "nonempty_output": bool(output.output.strip()),
        "no_markdown_or_prose_leakage": no_markdown_or_prose_leakage(output.output),
        "reference_compile_ok": reference.compile_ok,
        "prediction_compile_ok": prediction.compile_ok if comparable else None,
        "reference_import_ok": reference.import_ok,
        "prediction_import_ok": prediction.import_ok if comparable else None,
        "raw_exact_match": task.reference.strip() == output.output.strip(),
        "normalized_exact_match": normalize_text(task.reference) == normalize_text(output.output),
        "declaration_precision": decl_scores["precision"],
        "declaration_recall": decl_scores["recall"],
        "declaration_f1": decl_scores["f1"],
        "main_signature_match": None if ref_main is None or pred_main is None else ref_main == pred_main,
        "reference_uses_sorry_or_admit": reference.annotations.uses_sorry_or_admit,
        "prediction_uses_sorry_or_admit": prediction.annotations.uses_sorry_or_admit,
        "prediction_axiom_count": prediction.annotations.axiom_count,
        "prediction_noncomputable_count": prediction.annotations.noncomputable_count,
        "prediction_bodyless_theorem_count": prediction.annotations.bodyless_theorem_count,
        "diagnostic_counts": prediction.diagnostic_counts(),
        "lean_annotations": prediction.annotations.to_json(),
        "analysis": {
            "reference": reference.to_json(),
            "prediction": prediction.to_json(),
            "tool_dependent_metrics_available": comparable,
        },
    }
    for name, value in prediction.diagnostic_counts().items():
        metrics[f"diagnostic_{name}_count"] = value
    return metrics
