"""LeanAide prompt rendering and strict declaration recovery."""

from __future__ import annotations

from dataclasses import dataclass
import json
import re
from typing import Any, Callable

from .lean import LeanAnalysis, analyze_lean, annotations, extract_declarations
from .source_normalization import NormalizedTask

RENDERER_VERSION = "leanaide-minimal-v1"


def canonicalize_lean_aliases(text: str) -> str:
    """Replace pretty Unicode numeric aliases with portable core names."""
    return text.replace("ℕ", "Nat").replace("ℤ", "Int")


def render_definition_text(task: NormalizedTask) -> str:
    parts = [task.behavioral_text.strip()]
    parts.append(f"Source artifact kind: {task.artifact_kind}.")
    if task.source_signature:
        parts.append(f"Source signature: {task.source_signature}")
    if task.boolean_convention:
        parts.append(task.boolean_convention)
    if task.examples:
        parts.append(
            "Structured examples: "
            + json.dumps(task.examples, ensure_ascii=False, sort_keys=True)
        )
    if task.artifact_kind == "implementation":
        parts.append(
            "The source asks for an implementation. Do not synthesize its algorithm here; "
            "capture the requested observable input/output relation over opaque `impl`."
        )
    elif task.artifact_kind == "theorem":
        parts.append(
            "Preserve the theorem-oriented meaning as a proposition; do not generate a proof."
        )
    parts.append(
        "Produce exactly one `def problem_spec` returning `Prop`. Keep `impl` as an "
        "opaque binder and state observable behavior using existing Lean/Mathlib "
        "operations. For guarded list indexing use `xs[i]?`; do not use `List.get?`, "
        "`.get?`, `List.get!`, or `[i]!`. Do not define recursive or computational "
        "helpers. Do not include imports, proofs, `sorry`, `#eval`, or unrelated commands."
    )
    return "\n\n".join(parts)


@dataclass(frozen=True)
class RecoveryAttempt:
    text: str
    method: str
    start: int
    end: int


def response_candidates(payload: dict[str, Any]) -> list[dict[str, Any]]:
    found = []
    for index, item in enumerate(payload.get("outputs", [])):
        if not isinstance(item, dict):
            continue
        for kind in ("parsed", "unparsed"):
            value = item.get(kind)
            if isinstance(value, dict) and isinstance(value.get("text"), str) and value["text"].strip():
                found.append({"index": index, "kind": kind, "text": value["text"],
                              "diagnostic": value})
    return found


def candidate_rank(candidate: dict[str, Any]) -> tuple[int, int, int, int]:
    """Rank rejected candidates for one bounded repair request."""
    text = str(candidate.get("text", ""))
    diagnostic = candidate.get("diagnostic")
    diagnostic = diagnostic if isinstance(diagnostic, dict) else {}
    errors = diagnostic.get("cmdErrors") or diagnostic.get("errors") or []
    if not isinstance(errors, list):
        errors = [errors]
    return (
        candidate.get("kind") != "parsed",
        "def problem_spec" not in text,
        not bool(re.search(r"\(\s*impl\s*:", text)),
        len(errors),
    )


def concise_recovery_diagnostics(detail: dict[str, Any], *, limit: int = 6) -> list[str]:
    """Extract actionable, bounded Lean/shape messages from recovery details."""
    messages: list[str] = []

    def add(message: Any) -> None:
        normalized = re.sub(r"\s+", " ", str(message)).strip()
        if normalized and normalized not in messages:
            messages.append(normalized[:500])

    def visit(value: Any) -> None:
        if len(messages) >= limit:
            return
        if isinstance(value, dict):
            for error in value.get("errors", []):
                add(error)
            analysis = value.get("analysis")
            if isinstance(analysis, dict):
                for diagnostic in analysis.get("diagnostics", []):
                    if isinstance(diagnostic, dict):
                        add(diagnostic.get("message", diagnostic))
            for key in ("validation", "attempts"):
                visit(value.get(key))
        elif isinstance(value, list):
            for item in value:
                visit(item)

    visit(detail)
    if not messages:
        add(detail.get("status", "invalid artifact"))
    return messages[:limit]


def recovery_attempts(text: str) -> list[RecoveryAttempt]:
    attempts = []
    for match in re.finditer(r"```(?:lean|lean4)?\s*\n(.*?)```", text, re.I | re.S):
        attempts.append(RecoveryAttempt(match.group(1).strip(), "fenced_lean",
                                        match.start(1), match.end(1)))
    stripped = text.strip()
    if stripped:
        start = text.find(stripped)
        attempts.append(RecoveryAttempt(stripped, "complete_response", start, start + len(stripped)))
    starters = list(re.finditer(
        r"(?m)^\s*(?:def\s+problem_spec\b|def\b|theorem\b|lemma\b|opaque\b)", text
    ))
    starters.sort(key=lambda m: (
        not text[m.start():].lstrip().startswith("def problem_spec"), m.start()
    ))
    for match in starters:
        prefix = text[:match.start()]
        # Suffix recovery removes explanatory prose, never an earlier Lean
        # command. That prevents helpers, imports, and duplicate declarations
        # from being laundered into an apparently clean artifact.
        if re.search(
            r"(?m)^\s*(?:import\b|#|def\b|theorem\b|lemma\b|opaque\b|"
            r"structure\b|inductive\b|instance\b)",
            prefix,
        ):
            continue
        attempts.append(RecoveryAttempt(
            text[match.start():].strip(), "command_suffix", match.start(), len(text)
        ))
    unique, seen = [], set()
    for attempt in attempts:
        if attempt.text not in seen:
            unique.append(attempt)
            seen.add(attempt.text)
    return unique


def validate_problem_spec(
    text: str, *, analyzer: Callable[..., LeanAnalysis] = analyze_lean
) -> tuple[bool, dict[str, Any]]:
    declarations = extract_declarations(text)
    ann = annotations(text)
    errors = []
    first_declaration = re.search(
        r"(?m)^\s*(?:def|theorem|lemma|abbrev|structure|inductive|class|instance|axiom|opaque)\b",
        text,
    )
    if first_declaration and text[:first_declaration.start()].strip():
        errors.append("non-command text before declaration")
    if len(declarations) != 1 or declarations[0].kind != "def" or declarations[0].name != "problem_spec":
        errors.append("expected exactly one def problem_spec")
    if not re.search(r"\(\s*impl\s*:", text):
        errors.append("missing opaque impl binder")
    if not re.search(r":\s*Prop\s*:=", text):
        errors.append("problem_spec must return Prop")
    if ann.import_count or ann.uses_sorry_or_admit or re.search(
        r"(?m)^\s*#|^\s*(?:theorem|lemma|instance|inductive|structure)\b", text
    ):
        errors.append("forbidden command or placeholder")
    if re.search(r"(?m)^\s*(?:partial\s+)?def\s+(?!problem_spec\b)", text):
        errors.append("helper or impl implementation present")
    if re.search(r"\blet\s+rec\b", text):
        errors.append("recursive local helper present")
    if errors:
        return False, {"status": "artifact_shape_failed", "errors": errors}
    analysis = analyzer(text, role="prediction")
    if analysis.compile_ok is not True:
        counts = analysis.diagnostic_counts()
        status = "parse_failed" if counts["parse"] else "elaboration_failed"
        return False, {"status": status, "analysis": analysis.to_json()}
    return True, {"status": "accepted", "analysis": analysis.to_json()}


def recover_candidate(
    text: str, *, analyzer: Callable[..., LeanAnalysis] = analyze_lean
) -> tuple[str, dict[str, Any]]:
    diagnostics = []
    text = canonicalize_lean_aliases(text)
    for attempt in recovery_attempts(text):
        accepted, validation = validate_problem_spec(attempt.text, analyzer=analyzer)
        diagnostics.append({"method": attempt.method, "start": attempt.start,
                            "end": attempt.end, "validation": validation})
        if accepted:
            return attempt.text, {"extraction_method": attempt.method,
                                  "offsets": [attempt.start, attempt.end],
                                  "validation": validation}
    status = diagnostics[-1]["validation"]["status"] if diagnostics else "extraction_failed"
    return "", {"status": status, "attempts": diagnostics}
