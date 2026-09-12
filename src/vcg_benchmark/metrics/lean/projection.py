"""Task-aware canonical projection for Lean SpecGen artifacts."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re

from ...lean import strip_markdown_fence
from ...tasks import EvalTask
from .verina import _candidate_source

MATHLIB_CONTEXT = "import Mathlib"
MATHLIB_CONTEXT_FINGERPRINT = hashlib.sha256(MATHLIB_CONTEXT.encode()).hexdigest()


@dataclass(frozen=True)
class SpecGenProjection:
    available: bool
    source: str = ""
    strategy: str = ""
    reason: str = ""


def with_mathlib_context(source: str) -> str:
    clean = strip_markdown_fence(source).strip()
    clean = re.sub(r"(?m)^\s*import\s+Mathlib\s*$", "", clean).strip()
    return f"{MATHLIB_CONTEXT}\n\n{clean}\n"


def project_specgen_artifact(
    task: EvalTask, source: str, *, role: str
) -> SpecGenProjection:
    """Canonicalize dataset-specific formats without changing stored answers."""
    clean = strip_markdown_fence(source).strip()
    if not clean:
        return SpecGenProjection(False, reason="empty_artifact")
    signature = task.metadata.get("signature")
    tests = task.metadata.get("tests")
    if not isinstance(signature, dict) or not isinstance(tests, dict):
        return SpecGenProjection(True, clean, "declaration")
    parameters = signature.get("parameters")
    return_type = signature.get("return_type")
    if not isinstance(parameters, dict) or not isinstance(return_type, str):
        return SpecGenProjection(False, reason="invalid_verina_signature")
    names = parameters.get("param_name")
    types = parameters.get("param_type")
    if (
        not isinstance(names, list)
        or not isinstance(types, list)
        or len(names) != len(types)
        or not all(isinstance(value, str) for value in (*names, *types))
    ):
        return SpecGenProjection(False, reason="invalid_verina_parameters")
    binders = " ".join(f"({name} : {kind})" for name, kind in zip(names, types))
    try:
        canonical = _candidate_source(
            clean,
            binders=binders,
            parameter_names=names,
            parameter_types=types,
            return_type=return_type,
        )
    except (KeyError, TypeError, ValueError) as exc:
        return SpecGenProjection(False, reason=f"verina_projection_error:{exc}")
    # Source-preserving behavioral extraction no longer renames declarations.
    # Do not create a duplicate canonical name for legacy structural adapters.
    if re.search(r"(?m)^\s*(?:noncomputable\s+)?def\s+problem_spec\b", canonical):
        return SpecGenProjection(False, reason="projection_entrypoint_name_collision")
    canonical = re.sub(r"(?m)^def\s+candidate\b", "def problem_spec", canonical)
    return SpecGenProjection(True, canonical.strip(), f"verina_{role}_predicate")
