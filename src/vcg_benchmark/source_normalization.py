"""Provider-independent normalization for heterogeneous SpecGen sources."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import re
from typing import Any, Callable

NORMALIZATION_VERSION = "source-normalization-v1"


@dataclass(frozen=True)
class NormalizedTask:
    source_dataset: str
    source_id: str
    artifact_kind: str = "opaque_contract"
    source_signature: str = ""
    binders: tuple[dict[str, str], ...] = ()
    return_type: str = ""
    behavioral_text: str = ""
    preconditions: tuple[str, ...] = ()
    postconditions: tuple[str, ...] = ()
    examples: tuple[dict[str, Any], ...] = ()
    structured_metadata: dict[str, Any] = field(default_factory=dict)
    boolean_convention: str = ""
    expected_declaration_shape: str = "def problem_spec (impl : ...) (...) : Prop := ..."
    warnings: tuple[str, ...] = ()
    adapter: str = "passthrough"
    version: str = NORMALIZATION_VERSION

    def to_json(self) -> dict[str, Any]:
        return asdict(self)


def _safe_json(value: Any, fallback: Any) -> Any:
    if not isinstance(value, str):
        return value
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return fallback


def _passthrough(dataset: str, source_id: str, text: str, metadata: dict[str, Any]) -> NormalizedTask:
    return NormalizedTask(dataset, source_id, behavioral_text=text.strip(),
                          structured_metadata=dict(metadata),
                          warnings=("source-specific normalization not applied",))


def _clever(dataset: str, source_id: str, text: str, metadata: dict[str, Any]) -> NormalizedTask:
    signature = str(metadata.get("function_signature") or text.splitlines()[0]).strip()
    tests = _safe_json(metadata.get("test_cases"), [])
    examples = tuple(x for x in tests if isinstance(x, dict)) if isinstance(tests, list) else ()
    return NormalizedTask(
        dataset, source_id, source_signature=signature,
        return_type="Bool" if re.search(r"->\s*bool\b", signature, re.I) else "",
        behavioral_text="\n".join(text.splitlines()[1:]).strip().strip('"') or text.strip(),
        examples=examples,
        structured_metadata={"function_signature": signature, "test_cases": list(examples)},
        boolean_convention=(
            "For Boolean results state `impl args = decide (proposition)`."
            if re.search(r"->\s*(?:bool|Bool)\b", signature)
            else ""
        ),
        adapter="clever",
    )


def _verina(dataset: str, source_id: str, text: str, metadata: dict[str, Any]) -> NormalizedTask:
    signature = metadata.get("signature") if isinstance(metadata.get("signature"), dict) else {}
    params = signature.get("parameters") if isinstance(signature.get("parameters"), dict) else {}
    binders = tuple(
        {"name": str(name), "type": str(kind)}
        for name, kind in zip(params.get("param_name", []), params.get("param_type", []))
    )
    tests = metadata.get("tests") if isinstance(metadata.get("tests"), dict) else {}
    rejected = metadata.get("reject_inputs") if isinstance(metadata.get("reject_inputs"), dict) else {}
    return NormalizedTask(
        dataset, source_id, source_signature=json.dumps(signature, sort_keys=True),
        binders=binders, return_type=str(signature.get("return_type", "")),
        behavioral_text=text.strip(),
        examples=({"expected_cases": tests, "rejected_cases": rejected},),
        structured_metadata={"signature": signature, "tests": tests, "reject_inputs": rejected},
        adapter="verina", warnings=(() if signature else ("missing formal signature metadata",)),
    )


def _algoveri(dataset: str, source_id: str, text: str, metadata: dict[str, Any]) -> NormalizedTask:
    lowered = f"{metadata.get('output_kind', '')} {text[:240]}".lower()
    kind = "theorem" if "theorem" in lowered or "prove" in lowered else (
        "implementation" if "implement" in lowered else "opaque_contract"
    )
    return NormalizedTask(dataset, source_id, artifact_kind=kind, behavioral_text=text.strip(),
                          structured_metadata=dict(metadata), adapter="algoveri")


def _vericoding(dataset: str, source_id: str, text: str, metadata: dict[str, Any]) -> NormalizedTask:
    output_kind = str(metadata.get("output_kind", ""))
    kind = "theorem" if "theorem" in output_kind else (
        "implementation" if "implementation" in output_kind else "opaque_contract"
    )
    names = tuple(re.findall(r"\b(?:def|theorem|lemma)\s+([A-Za-z_][A-Za-z0-9_']*)", text))
    return NormalizedTask(
        dataset, source_id, artifact_kind=kind, behavioral_text=text.strip(),
        structured_metadata={"output_kind": output_kind, "declared_names": names,
                             "declaration_cardinality": len(names)},
        adapter="vericoding",
        expected_declaration_shape="preserve names/cardinality; prefer observable relations over recursive helpers",
    )


Adapter = Callable[[str, str, str, dict[str, Any]], NormalizedTask]
ADAPTERS: dict[str, Adapter] = {
    "amitayusht/clever": _clever,
    "sunblaze-ucb/verina": _verina,
    "zzzzzhy/algoveri": _algoveri,
    "beneficial-ai-foundation/vericoding": _vericoding,
}


def normalize_task(task: dict[str, Any], *, variant: str = "experimental") -> NormalizedTask:
    """Normalize public inputs without inspecting reference/output fields."""
    dataset = str(task.get("source_dataset", ""))
    metadata = task.get("metadata") if isinstance(task.get("metadata"), dict) else {}
    adapter = ADAPTERS.get(dataset, _passthrough) if variant != "baseline" else _passthrough
    return adapter(dataset, str(task.get("source_id", "")), str(task.get("input", "")), metadata)
