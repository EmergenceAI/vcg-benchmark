"""Dafny formatting, verification, extraction, and diagnostics.

This is the Dafny-side analysis layer used by metrics. It combines real Dafny
tool output with lightweight regex extraction. The regexes are not meant to be
a full parser; they give stable coarse signals for benchmark reporting.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from typing import Any, Literal

Role = Literal["reference", "prediction"]


@dataclass(frozen=True)
class Diagnostic:
    """A normalized Dafny diagnostic."""

    tool: str
    severity: str
    message: str
    category: str
    line: int | None = None
    column: int | None = None

    def to_json(self) -> dict[str, Any]:
        """Return a JSON-serializable diagnostic."""
        return asdict(self)


@dataclass(frozen=True)
class Declaration:
    """A Dafny declaration and its direct contract clauses."""

    kind: str
    name: str
    signature: str
    requires: tuple[str, ...] = ()
    ensures: tuple[str, ...] = ()
    modifies: tuple[str, ...] = ()
    decreases: tuple[str, ...] = ()

    def to_json(self) -> dict[str, Any]:
        """Return a JSON-serializable declaration."""
        return asdict(self)


@dataclass(frozen=True)
class HoleAnnotations:
    """Counts of Dafny constructs that can hide proof or implementation work."""

    assume_count: int = 0
    axiom_attribute_count: int = 0
    verify_false_count: int = 0
    bodyless_declaration_count: int = 0
    contract_level_escape_count: int = 0

    def to_json(self) -> dict[str, Any]:
        """Return a JSON-serializable annotation payload."""
        return asdict(self)


@dataclass(frozen=True)
class DafnyAnalysis:
    """Dafny tool and static analysis result for one artifact."""

    role: Role
    raw_text: str
    source_text: str
    formatted_text: str | None
    declarations: tuple[Declaration, ...]
    diagnostics: tuple[Diagnostic, ...]
    format_exit_code: int | None
    resolve_exit_code: int | None
    verify_exit_code: int | None
    dafny_found: bool
    skipped_reason: str = ""
    holes: HoleAnnotations = field(default_factory=HoleAnnotations)

    @property
    def format_ok(self) -> bool | None:
        """Return whether `dafny format --print` succeeded."""
        if not self.dafny_found:
            return None
        return self.format_exit_code == 0

    @property
    def compile_ok(self) -> bool | None:
        """Return whether `dafny resolve` accepted parsing, names, and types."""
        if not self.dafny_found or self.resolve_exit_code is None:
            return None
        return self.resolve_exit_code == 0

    @property
    def verify_ok(self) -> bool | None:
        """Return whether `dafny verify` completed with no errors."""
        if not self.dafny_found:
            return None
        return self.verify_exit_code == 0 and not any(d.severity == "error" for d in self.diagnostics)

    def diagnostic_counts(self) -> dict[str, int]:
        """Return counts for the benchmark's diagnostic classes."""
        names = [
            "parse",
            "type",
            "resolution",
            "precondition",
            "postcondition",
            "assertion",
            "termination",
            "other_verification",
            "warning",
        ]
        counts = {name: 0 for name in names}
        for diag in self.diagnostics:
            if diag.severity == "warning":
                counts["warning"] += 1
            elif diag.category in counts:
                counts[diag.category] += 1
            elif diag.severity == "error":
                counts["other_verification"] += 1
        return counts

    def to_json(self) -> dict[str, Any]:
        """Return compact structured analysis details."""
        return {
            "role": self.role,
            "formatted_text": self.formatted_text,
            "declarations": [d.to_json() for d in self.declarations],
            "diagnostics": [d.to_json() for d in self.diagnostics],
            "format_exit_code": self.format_exit_code,
            "resolve_exit_code": self.resolve_exit_code,
            "verify_exit_code": self.verify_exit_code,
            "dafny_found": self.dafny_found,
            "skipped_reason": self.skipped_reason,
            "holes": self.holes.to_json(),
        }


_DECL_RE = re.compile(
    r"^\s*(datatype|class|trait|module|lemma|method|function|predicate|ghost\s+function|ghost\s+predicate)\s+"
    r"([A-Za-z_][A-Za-z0-9_']*)[^\n{;]*",
    re.MULTILINE,
)
_CONTRACT_RE = re.compile(r"^\s*(requires|ensures|modifies|decreases)\s+(.+)$", re.MULTILINE)
_BODYLESS_RE = re.compile(
    r"^\s*(?:lemma|method|function|predicate|ghost\s+function|ghost\s+predicate)\s+"
    r"[A-Za-z_][A-Za-z0-9_']*[^\n{;]*(?:\n\s*(?:requires|ensures|modifies|decreases)\b[^\n]*)*\s*$",
    re.MULTILINE,
)


def strip_markdown_fence(text: str) -> str:
    """Remove one surrounding markdown fence, if present."""
    lines = text.strip().splitlines()
    if lines and lines[0].lstrip().startswith("```"):
        lines = lines[1:]
        for index, line in enumerate(lines):
            if line.strip() == "```":
                return "\n".join(lines[:index]).strip()
    return text.strip()


def normalize_text(text: str) -> str:
    """Normalize source text for coarse exact matching."""
    text = strip_markdown_fence(text)
    text = re.sub(r"//.*", "", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_atom(text: str) -> str:
    """Normalize a declaration or contract atom for set comparison."""
    text = re.sub(r"//.*", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().rstrip(";")


def extract_declarations(source: str) -> tuple[Declaration, ...]:
    """Extract Dafny declaration names, signatures, and direct contracts."""
    declarations: list[Declaration] = []
    matches = list(_DECL_RE.finditer(source))
    for index, match in enumerate(matches):
        # Attribute contract clauses to the declaration text up to the next
        # declaration. This intentionally favors simple, repeatable extraction
        # over trying to understand Dafny's full grammar.
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
        chunk = source[start:end]
        contracts: dict[str, list[str]] = {
            "requires": [],
            "ensures": [],
            "modifies": [],
            "decreases": [],
        }
        for contract in _CONTRACT_RE.finditer(chunk):
            contracts[contract.group(1)].append(normalize_atom(contract.group(0)))
        declarations.append(
            Declaration(
                kind=" ".join(match.group(1).split()),
                name=match.group(2),
                signature=normalize_atom(match.group(0)),
                requires=tuple(contracts["requires"]),
                ensures=tuple(contracts["ensures"]),
                modifies=tuple(contracts["modifies"]),
                decreases=tuple(contracts["decreases"]),
            )
        )
    return tuple(declarations)


def hole_annotations(source: str) -> HoleAnnotations:
    """Count proof/body holes and unsoundness escape hatches.

    These counts help distinguish a source file that verifies because it is
    genuinely strong from one that verifies by hiding obligations.
    """
    assume_count = len(re.findall(r"^\s*assume\b", source, re.MULTILINE))
    axiom_count = len(re.findall(r"\{:\s*axiom\s*\}", source))
    verify_false_count = len(re.findall(r"\{:\s*verify\s+false\s*\}", source))
    bodyless_count = len(_BODYLESS_RE.findall(source))
    contract_escape_count = len(
        re.findall(r"^\s*(?:requires|ensures)\b.*(?:assume|\{:.*(?:axiom|verify\s+false))", source, re.MULTILINE)
    )
    return HoleAnnotations(
        assume_count=assume_count,
        axiom_attribute_count=axiom_count,
        verify_false_count=verify_false_count,
        bodyless_declaration_count=bodyless_count,
        contract_level_escape_count=contract_escape_count,
    )


def classify_diagnostic(message: str, severity: str) -> str:
    """Classify Dafny text into benchmark diagnostic classes."""
    lowered = message.lower()
    if severity == "warning":
        return "warning"
    if "parse error" in lowered or "parser" in lowered or "invalid input" in lowered:
        return "parse"
    if "resolution/type errors" in lowered or "type error" in lowered or "type of" in lowered:
        return "type"
    if "unresolved" in lowered or "not found" in lowered or "member" in lowered:
        return "resolution"
    if "precondition" in lowered:
        return "precondition"
    if "postcondition" in lowered or "ensures" in lowered:
        return "postcondition"
    if "assertion" in lowered:
        return "assertion"
    if "termination" in lowered or "decreases" in lowered:
        return "termination"
    return "other_verification"


def _plain_diagnostic(tool: str, severity: str, text: str) -> Diagnostic:
    message = text.strip()[-4000:]
    return Diagnostic(
        tool=tool,
        severity=severity,
        message=message,
        category=classify_diagnostic(message, severity),
    )


def _json_diagnostics(text: str) -> tuple[Diagnostic, ...]:
    """Parse line-delimited JSON diagnostics from `dafny verify`."""
    diagnostics: list[Diagnostic] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        severity = str(payload.get("severity") or payload.get("level") or "info").lower()
        if severity == "information":
            severity = "info"
        message = str(payload.get("message") or payload.get("text") or payload)
        pos = payload.get("pos") if isinstance(payload.get("pos"), dict) else {}
        diagnostics.append(
            Diagnostic(
                tool="dafny verify",
                severity=severity,
                message=message,
                category=classify_diagnostic(message, severity),
                line=_as_int(pos.get("line") or payload.get("line")),
                column=_as_int(pos.get("column") or payload.get("column")),
            )
        )
    return tuple(diagnostics)


def _as_int(value: object) -> int | None:
    try:
        return int(str(value))
    except (TypeError, ValueError):
        return None


def analyze_dafny(
    text: str,
    *,
    role: Role,
    timeout_sec: float = 30.0,
    format_timeout_sec: float | None = None,
    resolve_timeout_sec: float | None = None,
    verify_timeout_sec: float | None = None,
    verification_time_limit_sec: float | None = None,
) -> DafnyAnalysis:
    """Run Dafny format/verify where available and extract static facts."""
    source = strip_markdown_fence(text)
    declarations = extract_declarations(source)
    holes = hole_annotations(source)
    dafny = shutil.which("dafny")
    if not dafny:
        return DafnyAnalysis(
            role=role,
            raw_text=text,
            source_text=source,
            formatted_text=None,
            declarations=declarations,
            diagnostics=(),
            format_exit_code=None,
            resolve_exit_code=None,
            verify_exit_code=None,
            dafny_found=False,
            skipped_reason="dafny not found",
            holes=holes,
        )

    diagnostics: list[Diagnostic] = []
    formatted: str | None = None
    format_exit: int | None = None
    resolve_exit: int | None = None
    verify_exit: int | None = None
    format_timeout = format_timeout_sec or timeout_sec
    resolve_timeout = resolve_timeout_sec or timeout_sec
    verify_timeout = verify_timeout_sec or timeout_sec
    assertion_timeout = verification_time_limit_sec or min(60.0, verify_timeout / 2)
    # Dafny commands operate on files, so each artifact gets an isolated temp
    # directory and a stable filename for clearer diagnostics.
    with tempfile.TemporaryDirectory(prefix="vcg-dafny-") as tmp:
        path = Path(tmp) / "Artifact.dfy"
        path.write_text(source + ("\n" if source and not source.endswith("\n") else ""), encoding="utf-8")
        try:
            # Formatting is used both as a quality signal and as a normalized
            # source representation when Dafny accepts the input.
            format_proc = subprocess.run(
                [dafny, "format", "--print", str(path)],
                text=True,
                capture_output=True,
                timeout=format_timeout,
                check=False,
            )
            format_exit = format_proc.returncode
            if format_proc.returncode == 0:
                formatted = format_proc.stdout
        except subprocess.TimeoutExpired:
            pass

        try:
            resolve_proc = subprocess.run(
                [dafny, "resolve", "--allow-warnings", str(path)],
                text=True,
                capture_output=True,
                timeout=resolve_timeout,
                check=False,
            )
            resolve_exit = resolve_proc.returncode
            if resolve_proc.returncode != 0:
                diagnostics.append(
                    _plain_diagnostic(
                        "dafny resolve", "error", resolve_proc.stderr or resolve_proc.stdout
                    )
                )
        except subprocess.TimeoutExpired:
            diagnostics.append(
                _plain_diagnostic(
                    "dafny resolve", "error", f"timed out after {resolve_timeout} seconds"
                )
            )

        # Verification cannot add information after parsing/resolution fails,
        # so avoid paying for a redundant verifier invocation in that case.
        if resolve_exit == 0:
            try:
                verify_proc = subprocess.run(
                    [
                        dafny,
                        "verify",
                        "--json-output",
                        "--verification-time-limit",
                        str(max(1, int(assertion_timeout))),
                        str(path),
                    ],
                    text=True,
                    capture_output=True,
                    timeout=verify_timeout,
                    check=False,
                )
                verify_exit = verify_proc.returncode
                diagnostics.extend(_json_diagnostics(verify_proc.stdout))
                if verify_proc.stderr.strip():
                    diagnostics.append(_plain_diagnostic("dafny verify", "warning", verify_proc.stderr))
                if verify_proc.returncode != 0 and not any(d.severity == "error" for d in diagnostics):
                    diagnostics.append(
                        _plain_diagnostic("dafny verify", "error", verify_proc.stdout or verify_proc.stderr)
                    )
            except subprocess.TimeoutExpired:
                diagnostics.append(
                    _plain_diagnostic(
                        "dafny verify", "error", f"timed out after {verify_timeout} seconds"
                    )
                )

    return DafnyAnalysis(
        role=role,
        raw_text=text,
        source_text=source,
        formatted_text=formatted,
        declarations=declarations,
        diagnostics=tuple(diagnostics),
        format_exit_code=format_exit,
        resolve_exit_code=resolve_exit,
        verify_exit_code=verify_exit,
        dafny_found=True,
        holes=holes,
    )
