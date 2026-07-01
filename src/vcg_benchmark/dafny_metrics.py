"""Metric computation for Dafny SpecGen outputs."""

from __future__ import annotations

from typing import Any, Iterable

from .agents import AgentOutput
from .dafny import DafnyAnalysis, Declaration, analyze_dafny, normalize_atom, normalize_text
from .tasks import SpecGenTask

DAFNY_METRIC_NAMES = [
    "agent_error",
    "latency_sec",
    "nonempty_output",
    "no_markdown_or_prose_leakage",
    "reference_format_ok",
    "reference_compile_ok",
    "reference_verify_ok",
    "prediction_format_ok",
    "prediction_compile_ok",
    "prediction_verify_ok",
    "raw_exact_match",
    "normalized_exact_match",
    "formatted_exact_match",
    "declaration_precision",
    "declaration_recall",
    "declaration_f1",
    "main_signature_match",
    "requires_precision",
    "requires_recall",
    "requires_f1",
    "ensures_precision",
    "ensures_recall",
    "ensures_f1",
    "contract_precision",
    "contract_recall",
    "contract_f1",
]


def no_markdown_or_prose_leakage(text: str) -> bool:
    """Return whether output looks like plain Dafny rather than chat prose."""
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


def _decl_atoms(declarations: Iterable[Declaration]) -> set[str]:
    return {f"{decl.kind}:{decl.name}" for decl in declarations}


def _contracts(declarations: Iterable[Declaration], names: tuple[str, ...]) -> set[str]:
    atoms: set[str] = set()
    for decl in declarations:
        for name in names:
            for value in getattr(decl, name):
                atoms.add(f"{decl.name}:{normalize_atom(value)}")
    return atoms


def _main_method_signature(declarations: tuple[Declaration, ...]) -> str | None:
    methods = [decl for decl in declarations if decl.kind == "method"]
    if not methods:
        return None
    solve = [decl for decl in methods if decl.name == "solve"]
    return normalize_atom((solve or methods)[0].signature)


def _tool_comparable(reference: DafnyAnalysis, prediction: DafnyAnalysis) -> bool:
    return (
        reference.dafny_found
        and prediction.dafny_found
        and reference.format_ok is True
        and reference.compile_ok is True
    )


def compute_dafny_metrics(
    task: SpecGenTask,
    output: AgentOutput,
    *,
    timeout_sec: float = 30.0,
) -> dict[str, Any]:
    """Compute the full Dafny SpecGen metric vector for one output."""
    reference = analyze_dafny(task.reference, role="reference", timeout_sec=timeout_sec)
    prediction = analyze_dafny(output.output, role="prediction", timeout_sec=timeout_sec)
    comparable = _tool_comparable(reference, prediction)

    decl_scores = precision_recall_f1(
        _decl_atoms(reference.declarations), _decl_atoms(prediction.declarations)
    )
    requires_scores = precision_recall_f1(
        _contracts(reference.declarations, ("requires",)),
        _contracts(prediction.declarations, ("requires",)),
    )
    ensures_scores = precision_recall_f1(
        _contracts(reference.declarations, ("ensures",)),
        _contracts(prediction.declarations, ("ensures",)),
    )
    contract_scores = precision_recall_f1(
        _contracts(reference.declarations, ("requires", "ensures", "modifies", "decreases")),
        _contracts(prediction.declarations, ("requires", "ensures", "modifies", "decreases")),
    )

    ref_main = _main_method_signature(reference.declarations)
    pred_main = _main_method_signature(prediction.declarations)
    formatted_exact = None
    if comparable and reference.formatted_text is not None and prediction.formatted_text is not None:
        formatted_exact = normalize_text(reference.formatted_text) == normalize_text(
            prediction.formatted_text
        )

    metrics: dict[str, Any] = {
        "agent_error": bool(output.error),
        "latency_sec": output.latency_sec,
        "nonempty_output": bool(output.output.strip()),
        "no_markdown_or_prose_leakage": no_markdown_or_prose_leakage(output.output),
        "reference_format_ok": reference.format_ok,
        "reference_compile_ok": reference.compile_ok,
        "reference_verify_ok": reference.verify_ok,
        "prediction_format_ok": prediction.format_ok if comparable else None,
        "prediction_compile_ok": prediction.compile_ok if comparable else None,
        "prediction_verify_ok": prediction.verify_ok if comparable else None,
        "raw_exact_match": task.reference.strip() == output.output.strip(),
        "normalized_exact_match": normalize_text(task.reference) == normalize_text(output.output),
        "formatted_exact_match": formatted_exact,
        "declaration_precision": decl_scores["precision"],
        "declaration_recall": decl_scores["recall"],
        "declaration_f1": decl_scores["f1"],
        "main_signature_match": None if ref_main is None or pred_main is None else ref_main == pred_main,
        "requires_precision": requires_scores["precision"],
        "requires_recall": requires_scores["recall"],
        "requires_f1": requires_scores["f1"],
        "ensures_precision": ensures_scores["precision"],
        "ensures_recall": ensures_scores["recall"],
        "ensures_f1": ensures_scores["f1"],
        "contract_precision": contract_scores["precision"],
        "contract_recall": contract_scores["recall"],
        "contract_f1": contract_scores["f1"],
        "diagnostic_counts": prediction.diagnostic_counts(),
        "hole_annotations": prediction.holes.to_json(),
        "analysis": {
            "reference": reference.to_json(),
            "prediction": prediction.to_json(),
            "tool_dependent_metrics_available": comparable,
        },
    }
    for name, value in prediction.diagnostic_counts().items():
        metrics[f"diagnostic_{name}_count"] = value
    for name, value in prediction.holes.to_json().items():
        metrics[f"hole_{name}"] = value
    return metrics
