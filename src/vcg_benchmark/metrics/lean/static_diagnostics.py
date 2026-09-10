"""Candidate-only static diagnostics; not emitted as public metric scores."""

import re

from .reference_similarity import _canonical_text

def nonvacuity_analysis(
    source: str, *, required_names: tuple[str, ...] = ()
) -> tuple[bool, list[str]]:
    """Detect conservative, obvious forms of vacuity and specification escape."""
    text = _canonical_text(source)
    compact = re.sub(r"\s+", " ", text).strip()
    reasons: list[str] = []
    if re.search(r"(?::=|=>)\s*(?:True|true)\s*$", compact):
        reasons.append("constant_true")
    if re.search(r"(?::=|=>)\s*(?:False|false)\s*$", compact):
        reasons.append("constant_false")
    if re.search(r"\b(?:sorry|admit)\b", compact):
        reasons.append("placeholder")
    if re.search(r"^\s*(?:axiom|opaque)\b", compact):
        reasons.append("trusted_declaration")

    # A binder that occurs only in its declaration is a useful warning for
    # dropped inputs/results. Ignore conventional proof and typeclass binders.
    binder_names = re.findall(r"[\(\{\[]\s*([A-Za-z_][A-Za-z0-9_']*)\s*:", compact)
    dropped = [
        name for name in binder_names
        if not name.startswith(("h", "_")) and len(re.findall(rf"\b{re.escape(name)}\b", compact)) < 2
    ]
    if dropped:
        reasons.append("unused_binders:" + ",".join(sorted(set(dropped))))
    missing = [name for name in required_names if not re.search(rf"\b{re.escape(name)}\b", compact)]
    if missing:
        reasons.append("unused_task_variables:" + ",".join(sorted(set(missing))))
    return not reasons, reasons
