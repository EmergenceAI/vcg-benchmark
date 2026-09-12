"""Execution orchestration for structural and behavioral SpecGen metrics."""

from __future__ import annotations

import time
from typing import Any

from ...tasks import EvalTask
from .verina import evaluate_verina_tests
from .preconditions import evaluate_precondition_recall

from .reference_similarity import logical_atom_f1, normalized_exact_match, signature_f1
# Compatibility export; this helper is not a public metric.
from .static_diagnostics import nonvacuity_analysis


def compute_fast_metrics(
    task: EvalTask,
    prediction: str,
    *,
    lean_workspace: Any = None,
    timeout_sec: float = 30.0,
    include_verina: bool = True,
    lean_import: str = "Mathlib",
) -> dict[str, Any]:
    """Compute cheap metrics and the test-based VERINA metric family."""
    started = time.monotonic()
    exact = normalized_exact_match(task.reference, prediction)
    sig_f1 = signature_f1(task.reference, prediction)
    atom_f1 = logical_atom_f1(task.reference, prediction)
    elapsed = time.monotonic() - started
    result = {
        "normalized_exact_match": exact,
        "signature_f1": sig_f1,
        "logical_atom_f1": atom_f1,
        "evaluation_time_sec": round(elapsed, 6),
        "metric_details": {},
    }
    if not include_verina:
        return result
    verina = evaluate_verina_tests(
        task,
        prediction,
        lean_workspace=lean_workspace,
        timeout_sec=timeout_sec,
        lean_import=lean_import,
    )
    result.update(
        {
            "positive_test_recall": verina.positive_test_recall,
            "negative_test_rejection": verina.negative_test_rejection,
            "behavioral_balanced_accuracy": verina.balanced_accuracy,
            "soundness_status": verina.soundness_status,
            "completeness_status": verina.completeness_status,
            "verina_pass_at_1": verina.pass_at_1,
        }
    )
    result["metric_details"].update(verina.details)
    recall, detail = evaluate_precondition_recall(
        task, prediction, lean_workspace=lean_workspace, timeout_sec=timeout_sec,
        lean_import=lean_import,
    )
    result["required_input_recall"] = recall
    result["metric_details"]["required_input_recall"] = detail
    result["evaluation_time_sec"] = round(time.monotonic() - started, 6)
    return result
