"""Literature-grounded metrics for Lean whole-proof generation.

The metric API deliberately separates mechanically checked correctness from
static proof-quality signals. A missing Lean/repository environment therefore
never turns a syntactically plausible proof into a reported success.
"""

from __future__ import annotations

from math import comb
from pathlib import Path
import re
import time
from typing import Any

from ...agents import AgentOutput
from ...lean import analyze_lean, annotations, strip_markdown_fence
from ...tasks import SpecGenTask

LEAN_PROOFGEN_METRIC_NAMES = [
    "proof_valid",
    "pass_at_1",
    "no_proof_placeholders",
    "proof_token_count",
    "proof_line_count",
    "helper_lemma_count",
    "have_count",
    "reference_proof_token_count",
    "proof_token_ratio",
    "proof_token_reduction",
]

_TOKEN_RE = re.compile(
    r'"""(?:.|\n)*?"""|"(?:\\.|[^"\\])*"|'
    r"[A-Za-z_][A-Za-z0-9_'.]*|[0-9]+(?:\.[0-9]+)?|"
    r":=|=>|<;>|<\|>|\|\||&&|==|!=|<=|>=|[^\s]",
    re.MULTILINE,
)


def _without_comments(source: str) -> str:
    """Remove nested Lean block comments and line comments for size metrics."""
    result: list[str] = []
    index = 0
    depth = 0
    while index < len(source):
        if source.startswith("/-", index):
            depth += 1
            index += 2
        elif depth and source.startswith("-/", index):
            depth -= 1
            index += 2
        elif depth:
            index += 1
        elif source.startswith("--", index):
            newline = source.find("\n", index)
            index = len(source) if newline < 0 else newline
        else:
            result.append(source[index])
            index += 1
    return "".join(result)


def lean_token_count(proof: str) -> int:
    """Count Lean lexical units while ignoring comments and formatting.

    This implements the language-token notion used by ProofOptimizer: comments
    and line breaks do not contribute, and an identifier counts as one token
    regardless of its character length.
    """
    return len(_TOKEN_RE.findall(_without_comments(strip_markdown_fence(proof))))


def proof_line_count(proof: str) -> int:
    """Count non-empty, non-comment proof lines."""
    return sum(1 for line in _without_comments(strip_markdown_fence(proof)).splitlines() if line.strip())


def assemble_proof_source(task_source: str, generated: str) -> str:
    """Assemble a ProofGen completion with its fixed theorem context.

    The bundled datasets contain a theorem ending in ``:=``. VeriSoftBench
    references redundantly begin with ``:= by`` whereas Clever references begin
    with ``by``; accepting both mirrors the upstream data formats.
    """
    completion = strip_markdown_fence(generated).strip()
    # A full source artifact is also accepted, which lets agents introduce
    # helper declarations before restating and proving the target theorem.
    if re.search(r"^\s*(?:import|namespace|section)\b", completion, re.MULTILINE):
        return completion
    # Support an agent returning auxiliary declarations followed by a
    # column-zero proof completion. Insert those declarations immediately
    # before the dataset's final target theorem.
    if re.match(r"^(?:lemma|theorem|def|abbrev)\b", completion):
        proof_starts = list(re.finditer(r"^by\b", completion, re.MULTILINE))
        theorem_starts = list(re.finditer(r"^\s*theorem\s+", task_source, re.MULTILINE))
        if proof_starts and theorem_starts:
            split = proof_starts[-1].start()
            helpers = completion[:split].rstrip()
            proof = completion[split:].lstrip()
            target = theorem_starts[-1].start()
            task_source = (
                task_source[:target].rstrip()
                + "\n\n"
                + helpers
                + "\n\n"
                + task_source[target:].lstrip()
            )
            completion = proof
    if task_source.rstrip().endswith(":=") and completion.startswith(":="):
        completion = completion[2:].lstrip()
    source = f"{task_source.rstrip()} {completion}\n"
    # Clever's stored contexts omit the Mathlib header used by its upstream
    # evaluator even though the tasks use Rat and Mathlib tactics.
    if not re.search(r"^\s*import\b", source, re.MULTILINE):
        source = f"import Mathlib\n\n{source}"
    return source


def estimate_pass_at_k(total_samples: int, correct_samples: int, k: int) -> float:
    """Unbiased pass@k estimator used by code/proof-generation benchmarks."""
    if not (0 <= correct_samples <= total_samples):
        raise ValueError("correct_samples must be between zero and total_samples")
    if not (1 <= k <= total_samples):
        raise ValueError("k must be between one and total_samples")
    if total_samples - correct_samples < k:
        return 1.0
    return 1.0 - comb(total_samples - correct_samples, k) / comb(total_samples, k)


def compute_lean_proofgen_metrics(
    task: SpecGenTask,
    output: AgentOutput,
    *,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
) -> dict[str, Any]:
    """Compute per-attempt correctness and proof-quality metrics."""
    prediction = strip_markdown_fence(output.output).strip()
    reference = strip_markdown_fence(task.reference).strip()
    prediction_tokens = lean_token_count(prediction)
    reference_tokens = lean_token_count(reference)
    ann = annotations(prediction)
    no_placeholders = not (
        ann.uses_sorry_or_admit
        or ann.axiom_count
        or ann.opaque_count
        or ann.bodyless_theorem_count
    )
    static_metrics: dict[str, Any] = {
        "no_proof_placeholders": no_placeholders,
        "proof_token_count": prediction_tokens,
        "proof_line_count": proof_line_count(prediction),
        "helper_lemma_count": len(
            re.findall(r"^\s*(?:lemma|theorem)\s+", _without_comments(prediction), re.MULTILINE)
        ),
        "have_count": len(re.findall(r"\bhave\b", _without_comments(prediction))),
        "reference_proof_token_count": reference_tokens,
        "proof_token_ratio": (
            round(prediction_tokens / reference_tokens, 6) if reference_tokens else None
        ),
    }
    if output.error or not prediction:
        reason = "agent_error" if output.error else "empty_prediction"
        return {
            "proof_valid": None if output.error else False,
            "pass_at_1": None if output.error else 0.0,
            **static_metrics,
            "proof_token_reduction": None,
            "metric_details": {
                "proof_valid": {"available": not output.error, "reason": reason, "raw": {}}
            },
        }

    source = assemble_proof_source(task.input, prediction)
    required_repo = str(task.metadata.get("lean_root") or "").strip()
    if required_repo and lean_workspace is None:
        return {
            "proof_valid": None,
            "pass_at_1": None,
            **static_metrics,
            "proof_token_reduction": None,
            "metric_details": {
                "proof_valid": {
                    "available": False,
                    "reason": f"missing_task_lean_workspace:{required_repo}",
                    "raw": {"assembled_source": source},
                }
            },
        }
    started = time.monotonic()
    analysis = analyze_lean(
        source,
        role="prediction",
        timeout_sec=timeout_sec,
        lean_workspace=lean_workspace,
    )
    elapsed = time.monotonic() - started
    # A proof with an escape hatch can compile, but is not a successful proof.
    proof_valid = analysis.compile_ok is True and no_placeholders
    reduction = None
    if proof_valid and reference_tokens:
        reduction = round(1.0 - prediction_tokens / reference_tokens, 6)
    reason = ""
    if analysis.compile_ok is None:
        reason = analysis.skipped_reason or "lean_not_found"
    elif analysis.compile_ok is False:
        reason = "lean_rejected"
    elif not no_placeholders:
        reason = "proof_escape_hatch"
    return {
        "proof_valid": proof_valid if analysis.compile_ok is not None else None,
        "pass_at_1": float(proof_valid) if analysis.compile_ok is not None else None,
        **static_metrics,
        "proof_token_reduction": reduction,
        "metric_details": {
            "proof_valid": {
                "available": analysis.compile_ok is not None,
                "reason": reason,
                "raw": {
                    "compile_ok": analysis.compile_ok,
                    "elapsed_sec": round(elapsed, 6),
                    "assembled_source": source,
                    "analysis": analysis.to_json(),
                },
            }
        },
    }
