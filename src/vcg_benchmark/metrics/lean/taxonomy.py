"""Evidence-based taxonomy for the built-in Lean SpecGen evaluators.

Families describe what is measured; inputs describe the oracle needed.
Execution groups are scheduling details, not semantic metric families.
Custom command adapters may impose additional input requirements.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class MetricClassification:
    family: str
    inputs: tuple[str, ...]
    method: str
    evidence_scope: str
    execution_group: str
    depends_on: tuple[str, ...] = ()


def _behavior(*inputs: str, depends_on: tuple[str, ...] = ()) -> MetricClassification:
    return MetricClassification(
        "behavioral", ("candidate_spec", "task_signature", "lean_environment", *inputs),
        "lean_example_execution", "bundled_finite_examples", "fast",
        depends_on,
    )


# Order is the public result/progress order. Keep scheduling separate from family.
LEAN_SPECGEN_TAXONOMY = {
    "typecheck_ok": MetricClassification(
        "validity", ("candidate_spec", "lean_environment"),
        "lean_elaboration", "syntactic_and_type_validity", "typecheck",
    ),
    "required_input_recall": _behavior("required_inputs", "explicit_precondition"),
    "normalized_exact_match": MetricClassification(
        "reference_similarity", ("candidate_spec", "reference_spec"),
        "normalized_text_equality", "textual_proxy", "fast",
    ),
    "signature_f1": MetricClassification(
        "reference_similarity", ("candidate_spec", "reference_spec"),
        "signature_token_overlap", "structural_proxy", "fast",
    ),
    "logical_atom_f1": MetricClassification(
        "reference_similarity", ("candidate_spec", "reference_spec"),
        "logical_token_overlap", "structural_proxy", "fast",
    ),
    "positive_test_recall": _behavior("positive_examples"),
    "negative_test_rejection": _behavior("negative_examples"),
    "behavioral_balanced_accuracy": _behavior(
        "positive_examples", "negative_examples",
        depends_on=("positive_test_recall", "negative_test_rejection"),
    ),
    "soundness_status": _behavior(
        "negative_examples", depends_on=("negative_test_rejection",),
    ),
    "completeness_status": _behavior(
        "positive_examples", depends_on=("positive_test_recall",),
    ),
    "verina_pass_at_1": _behavior(
        "positive_examples", "negative_examples",
        depends_on=("soundness_status", "completeness_status"),
    ),
    "evaluation_time_sec": MetricClassification(
        "telemetry", (), "wall_clock", "fast_group_only", "fast",
    ),
    "beq": MetricClassification(
        "reference_equivalence", ("candidate_spec", "reference_spec", "lean_environment"),
        "bidirectional_proof_search", "formal_comparison_of_projected_statements", "beq",
    ),
    "gted": MetricClassification(
        "reference_similarity", ("candidate_spec", "reference_spec"),
        "generalized_tree_edit_similarity", "structural_proxy", "gted",
    ),
    "leanscorer": MetricClassification(
        "intent_alignment", ("candidate_spec", "natural_language_intent"),
        "llm_judge", "probabilistic_semantic_judgment", "leanscorer",
    ),
    "signal_coverage_cell": MetricClassification(
        "derived_diagnostic", ("candidate_spec", "reference_spec", "lean_environment"),
        "typecheck_cross_gted_threshold", "validity_and_similarity_proxy", "derived",
        ("typecheck_ok", "gted"),
    ),
}


def metrics_in_family(family: str) -> tuple[str, ...]:
    """Select by meaning, independently of evaluator scheduling."""
    return tuple(name for name, spec in LEAN_SPECGEN_TAXONOMY.items() if spec.family == family)
