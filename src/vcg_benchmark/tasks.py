"""Task model for benchmark rows.

Dataset CSVs are intentionally converted into one stable Python object before
the rest of the harness sees them. That keeps agent payloads, metric code, and
reporting code aligned as new backends are added.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from typing import Any


@dataclass(frozen=True)
class SpecGenTask:
    """One natural-language-to-formal-language benchmark task."""

    task_id: str
    input: str
    reference: str
    language: str
    stage: str
    source_dataset: str
    source_split: str
    source_id: str
    task_family_id: str
    license: str
    metadata: dict[str, Any]
    backend: str = "dafny"

    def to_json(self) -> dict[str, Any]:
        """Return the public task payload sent to black-box agents.

        `output` is kept as a compatibility alias for `reference`, because many
        public NL-to-code datasets use input/output column names.
        """
        data = asdict(self)
        data["output"] = self.reference
        return data


def task_from_row(row: dict[str, str], row_index: int) -> SpecGenTask:
    """Convert a dataset CSV row into a validated SpecGen task."""
    stage = row.get("stage", "").strip().lower()
    language = row.get("language", "").strip().lower()
    if stage not in {"specgen", "proofgen"}:
        raise ValueError(f"expected stage='specgen' or 'proofgen', got {stage!r}")
    if stage == "proofgen" and language not in {"lean", "lean4"}:
        raise ValueError("proofgen currently requires language='lean4'")
    if language == "dafny":
        backend = "dafny"
    elif language in {"lean", "lean4"}:
        backend = "lean"
    else:
        raise ValueError(f"expected language='dafny' or 'lean4', got {language!r}")
    metadata_raw = row.get("metadata_json") or "{}"
    try:
        metadata = json.loads(metadata_raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid metadata_json at row {row_index}: {exc}") from exc
    source_dataset = row.get("source_dataset", "")
    source_id = row.get("source_id", "")
    task_id = f"{stage}:{backend}:{source_dataset}:{source_id}:{row_index}"
    return SpecGenTask(
        task_id=task_id,
        input=row.get("input", ""),
        reference=row.get("output", ""),
        language=row.get("language", ""),
        stage=row.get("stage", ""),
        source_dataset=source_dataset,
        source_split=row.get("source_split", ""),
        source_id=source_id,
        task_family_id=row.get("task_family_id", ""),
        license=row.get("license", ""),
        metadata=metadata,
        backend=backend,
    )
