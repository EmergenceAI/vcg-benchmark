"""Paper-grounded metric catalog for SpecGen evaluation.

The catalog is the human-readable contract for result rows. Keep it in sync
with `DAFNY_METRIC_NAMES`, `LEAN_METRIC_NAMES`, and the dictionaries returned by
the metric computation modules.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

Backend = Literal["dafny", "lean"]


@dataclass(frozen=True)
class MetricDefinition:
    """Public description for one principled SpecGen metric."""

    name: str
    category: str
    backend: Backend
    metric_type: str
    description: str
    requires: str = ""
    availability: str = "always"

    def to_json(self) -> dict[str, str]:
        return asdict(self)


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
        requires="VeriEquivBench library plus implementation artifact",
        availability="conditional",
    ),
    MetricDefinition(
        "vdr",
        "Variant Discriminative Rate",
        "dafny",
        "numeric",
        "Single scalar Variant Discriminative Rate from the paper implementation. None means unavailable; see metric_details for the reason.",
        requires="SpecSyn/VDR library plus mutant artifacts",
        availability="conditional",
    ),
]


LEAN_CATALOG = [
    MetricDefinition(
        "typecheck_ok",
        "Typecheck Rate",
        "lean",
        "boolean",
        "Whether Lean elaborates/typechecks the generated artifact.",
        requires="Lean",
    ),
    MetricDefinition(
        "beq",
        "BEq+",
        "lean",
        "numeric",
        "Single scalar BEq/BEq+ bidirectional symbolic equivalence score. Boolean equivalence is mapped to 1.0/0.0; None means unavailable.",
        requires="Paper implementation command/library",
        availability="conditional",
    ),
    MetricDefinition(
        "gted",
        "GTED",
        "lean",
        "numeric",
        "Single scalar Generalized Tree Edit Distance similarity from the official implementation. None means unavailable.",
        requires="XiaoyangLiu-sjtu/GTED",
        availability="conditional",
    ),
    MetricDefinition(
        "leanscorer",
        "LeanScorer",
        "lean",
        "numeric",
        "Single scalar Mathesis LeanScorer semantic consistency score. None means unavailable.",
        requires="Mathesis LeanScorer implementation plus configured LLM API or command",
        availability="conditional",
    ),
    MetricDefinition(
        "proofscore",
        "ProofScore",
        "lean",
        "numeric",
        "Single scalar ProofFlow ProofScore. None means unavailable.",
        requires="ProofFlow library plus proof DAG metadata and configured scorer",
        availability="conditional",
    ),
    MetricDefinition(
        "signal_coverage_cell",
        "Signal-Coverage Matrix",
        "lean",
        "categorical",
        "Crosses typecheck success with semantic-equivalence success: TS, TO, SO, BF, or unavailable.",
        availability="conditional",
    ),
]


CATALOG_BY_BACKEND: dict[Backend, list[MetricDefinition]] = {
    "dafny": DAFNY_CATALOG,
    "lean": LEAN_CATALOG,
}


def metric_catalog(backend: Backend) -> list[MetricDefinition]:
    """Return metric definitions for one backend."""
    return list(CATALOG_BY_BACKEND[backend])


def metric_catalog_json(backend: Backend) -> list[dict[str, str]]:
    """Return JSON-serializable metric definitions for reports."""
    return [definition.to_json() for definition in metric_catalog(backend)]
