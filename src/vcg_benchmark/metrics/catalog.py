"""Public metric catalog across backends and generation stages.

The catalog is the human-readable contract for result rows. Keep it in sync
with `DAFNY_METRIC_NAMES`, `LEAN_METRIC_NAMES`, and the dictionaries returned by
the metric computation modules.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from typing import Any, Literal

Backend = Literal["dafny", "lean"]


@dataclass(frozen=True)
class MetricDefinition:
    """Public description for one principled SpecGen metric."""

    name: str
    category: str
    backend: Backend
    metric_type: str
    description: str
    direction: Literal["higher", "lower", ""] = ""
    requires: str = ""
    availability: str = "always"
    family: str = ""
    inputs: tuple[str, ...] = ()
    method: str = ""
    evidence_scope: str = ""
    execution_group: str = ""
    depends_on: tuple[str, ...] = ()

    def to_json(self) -> dict[str, Any]:
        result = asdict(self)
        result["inputs"] = list(self.inputs)
        result["depends_on"] = list(self.depends_on)
        return result


DAFNY_CATALOG = [
    MetricDefinition(
        "typecheck_ok",
        "Typecheck Rate",
        "dafny",
        "boolean",
        "Whether Dafny parses, resolves, and typechecks the generated artifact.",
        requires="Dafny",
    ),
    MetricDefinition(
        "verify_ok",
        "Typecheck Rate",
        "dafny",
        "boolean",
        "Whether Dafny verifies the generated artifact.",
        requires="Dafny",
    ),
    MetricDefinition(
        "equivalence_score",
        "Equivalence Score",
        "dafny",
        "numeric",
        "Single scalar ground-truth-free Dafny equivalence score from the paper implementation. None means unavailable; see metric_details for the reason.",
        direction="higher",
        requires="VeriEquivBench library plus implementation artifact",
        availability="conditional",
    ),
]


LEAN_CATALOG = [
    MetricDefinition(
        "required_input_recall", "Precondition evaluation", "lean", "numeric",
        "Fraction of bundled required inputs accepted by an explicitly separated candidate precondition; finite evidence only.",
        direction="higher", requires="Explicit VERINA precondition/postcondition pair, required inputs and Lean",
        availability="conditional",
    ),
    MetricDefinition(
        "typecheck_ok",
        "Typecheck Rate",
        "lean",
        "boolean",
        "Whether Lean elaborates/typechecks the generated artifact.",
        requires="Lean",
    ),
    MetricDefinition(
        "normalized_exact_match",
        "Reference similarity",
        "lean",
        "boolean",
        "Exact match after stripping comments, Markdown fences, whitespace differences, and the first declaration name.",
    ),
    MetricDefinition(
        "signature_f1",
        "Reference similarity",
        "lean",
        "numeric",
        "Multiset F1 over the generated and reference declaration signatures, including binder and type structure.",
        direction="higher",
    ),
    MetricDefinition(
        "logical_atom_f1",
        "Reference similarity",
        "lean",
        "numeric",
        "Multiset F1 over referenced constants, predicates, and logical or arithmetic operators.",
        direction="higher",
    ),
    MetricDefinition(
        "positive_test_recall",
        "VERINA behavioral evaluation",
        "lean",
        "numeric",
        "Fraction of expected-output cases accepted by the generated specification.",
        direction="higher",
        requires="VERINA-compatible signature and positive test metadata plus Lean",
        availability="conditional",
    ),
    MetricDefinition(
        "negative_test_rejection",
        "VERINA behavioral evaluation",
        "lean",
        "numeric",
        "Fraction of unexpected-output cases rejected by the generated specification.",
        direction="higher",
        requires="VERINA-compatible signature and negative test metadata plus Lean",
        availability="conditional",
    ),
    MetricDefinition(
        "behavioral_balanced_accuracy",
        "VERINA behavioral evaluation",
        "lean",
        "numeric",
        "Mean of positive-test recall and negative-test rejection.",
        direction="higher",
        requires="VERINA-compatible tests plus Lean",
        availability="conditional",
    ),
    MetricDefinition(
        "soundness_status",
        "VERINA behavioral evaluation",
        "lean",
        "categorical",
        "proved when every bundled negative test is rejected, refuted on a counterexample, otherwise unavailable.",
        requires="VERINA-compatible negative tests plus Lean",
        availability="conditional",
    ),
    MetricDefinition(
        "completeness_status",
        "VERINA behavioral evaluation",
        "lean",
        "categorical",
        "proved when every bundled positive test is accepted, refuted on a counterexample, otherwise unavailable.",
        requires="VERINA-compatible positive tests plus Lean",
        availability="conditional",
    ),
    MetricDefinition(
        "verina_pass_at_1",
        "VERINA pass@1",
        "lean",
        "numeric",
        "Single-attempt VERINA success: 1 only when all positive and negative behavioral checks pass.",
        direction="higher",
        requires="VERINA-compatible positive and negative tests plus Lean",
        availability="conditional",
    ),
    MetricDefinition(
        "evaluation_time_sec",
        "Evaluation cost",
        "lean",
        "numeric",
        "Wall-clock time for the fast structural and VERINA behavioral metric family.",
        direction="lower",
    ),
    MetricDefinition(
        "beq",
        "BEq+",
        "lean",
        "numeric",
        "Single scalar BEq+ bidirectional symbolic equivalence score from LeanInteract. Boolean equivalence is mapped to 1.0/0.0; None means unavailable.",
        direction="higher",
        requires="augustepoiroux/LeanInteract checkout and a Lean Mathlib workspace",
        availability="conditional",
    ),
    MetricDefinition(
        "gted",
        "GTED",
        "lean",
        "numeric",
        "Single scalar Generalized Tree Edit Distance similarity from the official implementation. None means unavailable.",
        direction="higher",
        requires="XiaoyangLiu-sjtu/GTED",
        availability="conditional",
    ),
    MetricDefinition(
        "leanscorer",
        "LeanScorer",
        "lean",
        "numeric",
        "Single scalar Mathesis LeanScorer semantic consistency score. None means unavailable.",
        direction="higher",
        requires="Mathesis LeanScorer implementation plus configured LLM API or command",
        availability="conditional",
    ),
    MetricDefinition(
        "signal_coverage_cell",
        "Signal-Coverage Matrix",
        "lean",
        "categorical",
        "Crosses Lean elaboration with GTED semantic equivalence at the paper-calibrated 0.5 threshold: TS, TO, SO, BF, or unavailable.",
        requires="Lean typechecking plus the already-computed GTED score",
        availability="conditional",
    ),
]

LEAN_PROOFGEN_CATALOG = [
    MetricDefinition(
        "proof_valid", "Correctness", "lean", "boolean",
        "Whether Lean accepts the generated proof in the task context without generated proof escape hatches.",
        requires="The task's pinned Lean/Lake repository environment",
        availability="conditional",
    ),
    MetricDefinition(
        "pass_at_1", "Pass@k", "lean", "numeric",
        "Single-attempt pass@1. Multi-sample pass@k uses the canonical unbiased estimator.",
        direction="higher", requires="proof_valid", availability="conditional",
    ),
    MetricDefinition(
        "no_proof_placeholders", "Trust", "lean", "boolean",
        "Whether generated text contains no sorry, admit, axiom, opaque, or bodyless helper theorem.",
    ),
    MetricDefinition(
        "proof_token_count", "Concision", "lean", "numeric",
        "Lean lexical-unit count of the generated proof, ignoring comments and formatting.",
        direction="lower",
    ),
    MetricDefinition(
        "proof_line_count", "Concision", "lean", "numeric",
        "Non-empty, non-comment generated proof lines.", direction="lower",
    ),
    MetricDefinition(
        "helper_lemma_count", "Structure", "lean", "numeric",
        "Generated top-level lemma and theorem declaration count.",
    ),
    MetricDefinition(
        "have_count", "Structure", "lean", "numeric",
        "Number of generated local `have` proof steps.",
    ),
    MetricDefinition(
        "reference_proof_token_count", "Reference comparison", "lean", "numeric",
        "Lean lexical-unit count of the dataset reference proof.", direction="lower",
    ),
    MetricDefinition(
        "proof_token_ratio", "Reference comparison", "lean", "numeric",
        "Generated proof token count divided by reference proof token count.", direction="lower",
    ),
    MetricDefinition(
        "proof_token_reduction", "Reference comparison", "lean", "numeric",
        "ProofOptimizer-style relative token reduction, 1 - generated/reference; reported only for valid proofs.",
        direction="higher", requires="valid generated proof and dataset reference",
        availability="conditional",
    ),
]


CATALOG_BY_BACKEND: dict[Backend, list[MetricDefinition]] = {
    "dafny": DAFNY_CATALOG,
    "lean": LEAN_CATALOG,
}


def metric_catalog(backend: Backend, stage: str = "specgen") -> list[MetricDefinition]:
    """Return metric definitions for one backend."""
    if stage == "proofgen":
        if backend != "lean":
            raise ValueError("proofgen metrics currently support only Lean")
        return list(LEAN_PROOFGEN_CATALOG)
    if backend == "lean":
        from .lean.taxonomy import LEAN_SPECGEN_TAXONOMY

        return [
            replace(definition, **asdict(LEAN_SPECGEN_TAXONOMY[definition.name]))
            for definition in LEAN_CATALOG
        ]
    return list(CATALOG_BY_BACKEND[backend])


def metric_catalog_json(backend: Backend, stage: str = "specgen") -> list[dict[str, Any]]:
    """Return JSON-serializable metric definitions for reports."""
    return [definition.to_json() for definition in metric_catalog(backend, stage)]
