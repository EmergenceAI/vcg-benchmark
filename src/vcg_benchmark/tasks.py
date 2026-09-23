"""Separate public agent inputs from private evaluation records."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
import json
from typing import Any

AGENT_PROTOCOL_VERSION = "agent-task-v2"


def agent_metadata(source_dataset: str, metadata: dict[str, Any]) -> dict[str, Any]:
    """Project reviewed problem context; unknown fields are private by default.

    Nested signatures are reconstructed too: allowing an entire dictionary would
    let future dataset fields silently expose answers or tests.
    """
    public: dict[str, Any] = {}
    if source_dataset == "sunblaze-ucb/verina":
        signature = metadata.get("signature")
        if isinstance(signature, dict):
            clean = {}
            for key in ("name", "return_type"):
                if isinstance(signature.get(key), str):
                    clean[key] = signature[key]
            parameters = signature.get("parameters")
            if isinstance(parameters, dict):
                clean["parameters"] = {
                    key: list(parameters[key])
                    for key in ("param_name", "param_type")
                    if isinstance(parameters.get(key), list)
                    and all(isinstance(value, str) for value in parameters[key])
                }
            public["signature"] = clean
    if source_dataset == "amitayusht/clever":
        if isinstance(metadata.get("function_signature"), str):
            public["function_signature"] = metadata["function_signature"]
    if source_dataset == "beneficial-ai-foundation/vericoding":
        if isinstance(metadata.get("output_kind"), str):
            public["output_kind"] = metadata["output_kind"]
    return public


@dataclass(frozen=True)
class AgentTask:
    """Only public problem context and routing identifiers, never an answer."""

    task_id: str
    input: str
    language: str
    stage: str
    source_dataset: str
    source_id: str
    backend: str = "dafny"
    metadata: dict[str, Any] = field(default_factory=dict)
    # Runner-owned control, deliberately separate from dataset metadata.
    generation_max_tokens: int | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "metadata", agent_metadata(self.source_dataset, self.metadata))

    def to_json(self) -> dict[str, Any]:
        data = asdict(self)
        data["metadata"] = agent_metadata(self.source_dataset, self.metadata)
        data["protocol_version"] = AGENT_PROTOCOL_VERSION
        return data


@dataclass(frozen=True)
class EvalTask:
    """Evaluator-owned row, composed of public inputs and private gold data."""

    agent_task: AgentTask
    reference: str
    source_split: str
    task_family_id: str
    license: str
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_fields(
        cls, *, task_id: str, input: str, reference: str, language: str,
        stage: str, source_dataset: str, source_split: str, source_id: str,
        task_family_id: str, license: str, metadata: dict[str, Any],
        backend: str = "dafny",
    ) -> EvalTask:
        """Build a composed evaluation record from the flat dataset schema."""
        return cls(
            agent_task=AgentTask(
                task_id=task_id, input=input, language=language, stage=stage,
                source_dataset=source_dataset, source_id=source_id, backend=backend,
                metadata=metadata,
            ),
            reference=reference, source_split=source_split,
            task_family_id=task_family_id, license=license, metadata=deepcopy(metadata),
        )

    def to_json(self) -> dict[str, Any]:
        """Private serialization for evaluation fingerprints, never agent stdin."""
        data = asdict(self)
        data["agent_task"] = self.agent_task.to_json()
        return data

    @property
    def task_id(self) -> str:
        return self.agent_task.task_id

    @property
    def input(self) -> str:
        return self.agent_task.input

    @property
    def language(self) -> str:
        return self.agent_task.language

    @property
    def stage(self) -> str:
        return self.agent_task.stage

    @property
    def source_dataset(self) -> str:
        return self.agent_task.source_dataset

    @property
    def source_id(self) -> str:
        return self.agent_task.source_id

    @property
    def backend(self) -> str:
        return self.agent_task.backend


def task_from_row(row: dict[str, str], row_index: int) -> EvalTask:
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
    if not isinstance(metadata, dict):
        raise ValueError(f"metadata_json must be an object at row {row_index}")
    source_dataset = row.get("source_dataset", "")
    source_id = row.get("source_id", "")
    task_id = f"{stage}:{backend}:{source_dataset}:{source_id}:{row_index}"
    return EvalTask.from_fields(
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
