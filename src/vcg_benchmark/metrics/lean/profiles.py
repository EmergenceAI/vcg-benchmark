"""Named Lean SpecGen metric profiles."""

from __future__ import annotations

LEAN_SPECGEN_COMMON_PROFILE = "lean-specgen-common-v1"
LEAN_SPECGEN_FULL_PROFILE = "lean-specgen-full-v1"
DEFAULT_LEAN_SPECGEN_PROFILE = LEAN_SPECGEN_FULL_PROFILE

COMMON_METRICS = (
    "typecheck_ok",
    "normalized_exact_match",
    "signature_f1",
    "logical_atom_f1",
    "beq",
    "gted",
    "signal_coverage_cell",
)


def is_common_profile(profile: str) -> bool:
    return profile == LEAN_SPECGEN_COMMON_PROFILE


def validate_profile(profile: str) -> str:
    if profile not in {LEAN_SPECGEN_COMMON_PROFILE, LEAN_SPECGEN_FULL_PROFILE}:
        raise ValueError(f"unsupported Lean SpecGen metric profile: {profile}")
    return profile
