"""Lean checking, extraction, and diagnostics for SpecGen artifacts.

Collect session diagnostics and extract coarse declaration/placeholder signals.
The transport and process lifecycle live in lean_session.py.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
from typing import Any, Literal

from .lean_session import LeanSession, current_session_pool

Role = Literal["reference", "prediction"]


@dataclass(frozen=True)
class LeanDiagnostic:
    """A normalized Lean diagnostic."""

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
class LeanDeclaration:
    """A Lean declaration extracted from source text."""

    kind: str
    name: str
    signature: str

    def to_json(self) -> dict[str, Any]:
        """Return a JSON-serializable declaration."""
        return asdict(self)


@dataclass(frozen=True)
class LeanAnnotations:
    """Counts of Lean constructs relevant to SpecGen quality."""

    sorry_count: int = 0
    admit_count: int = 0
    axiom_count: int = 0
    opaque_count: int = 0
    noncomputable_count: int = 0
    bodyless_theorem_count: int = 0
    import_count: int = 0

    @property
    def uses_sorry_or_admit(self) -> bool:
        """Return whether source contains a proof placeholder."""
        return self.sorry_count > 0 or self.admit_count > 0

    def to_json(self) -> dict[str, Any]:
        """Return a JSON-serializable annotation payload."""
        data = asdict(self)
        data["uses_sorry_or_admit"] = self.uses_sorry_or_admit
        return data


@dataclass(frozen=True)
class LeanAnalysis:
    """Lean tool and static analysis result for one artifact."""

    role: Role
    raw_text: str
    source_text: str
    declarations: tuple[LeanDeclaration, ...]
    diagnostics: tuple[LeanDiagnostic, ...]
    exit_code: int | None
    lean_found: bool
    tool_command: tuple[str, ...] = ()
    tool_workspace: str = ""
    skipped_reason: str = ""
    annotations: LeanAnnotations = field(default_factory=LeanAnnotations)

    @property
    def compile_ok(self) -> bool | None:
        """Return whether Lean accepted the source without errors."""
        if not self.lean_found:
            return None
        return self.exit_code == 0 and not any(d.severity == "error" for d in self.diagnostics)

    @property
    def import_ok(self) -> bool | None:
        """Return whether no import diagnostic occurred."""
        if not self.lean_found:
            return None
        return not any(d.category == "import" and d.severity == "error" for d in self.diagnostics)

    def diagnostic_counts(self) -> dict[str, int]:
        """Return counts for Lean diagnostic classes."""
        names = ["parse", "elaboration", "type", "import", "termination", "other", "warning"]
        counts = {name: 0 for name in names}
        for diag in self.diagnostics:
            if diag.severity == "warning":
                counts["warning"] += 1
            elif diag.category in counts:
                counts[diag.category] += 1
            elif diag.severity == "error":
                counts["other"] += 1
        return counts

    def to_json(self) -> dict[str, Any]:
        """Return compact structured analysis details."""
        return {
            "role": self.role,
            "declarations": [d.to_json() for d in self.declarations],
            "diagnostics": [d.to_json() for d in self.diagnostics],
            "exit_code": self.exit_code,
            "lean_found": self.lean_found,
            "tool_command": list(self.tool_command),
            "tool_workspace": self.tool_workspace,
            "skipped_reason": self.skipped_reason,
            "annotations": self.annotations.to_json(),
        }


_DECL_RE = re.compile(
    r"^\s*(def|theorem|lemma|abbrev|structure|inductive|class|instance|axiom|opaque)\s+"
    r"([A-Za-z_][A-Za-z0-9_'.]*)[^\n]*",
    re.MULTILINE,
)
_THEOREM_RE = re.compile(r"^\s*(theorem|lemma)\s+[A-Za-z_][A-Za-z0-9_'.]*", re.MULTILINE)


def strip_markdown_fence(text: str) -> str:
    """Remove one surrounding Markdown fence, if present."""
    lines = text.strip().splitlines()
    if lines and lines[0].lstrip().startswith("```"):
        lines = lines[1:]
        for index, line in enumerate(lines):
            if line.strip() == "```":
                return "\n".join(lines[:index]).strip()
    return text.strip()


def normalize_text(text: str) -> str:
    """Normalize Lean source text for coarse exact matching."""
    text = strip_markdown_fence(text)
    text = re.sub(r"/-.*?-/", "", text, flags=re.DOTALL)
    text = re.sub(r"--.*", "", text)
    return re.sub(r"\s+", " ", text).strip()


def normalize_atom(text: str) -> str:
    """Normalize a declaration atom for set comparison."""
    text = re.sub(r"--.*", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_declarations(source: str) -> tuple[LeanDeclaration, ...]:
    """Extract Lean declaration names and first-line signatures."""
    return tuple(
        LeanDeclaration(
            kind=match.group(1),
            name=match.group(2),
            signature=normalize_atom(match.group(0)),
        )
        for match in _DECL_RE.finditer(source)
    )


def annotations(source: str) -> LeanAnnotations:
    """Count Lean placeholders, imports, and declaration escape hatches."""
    declarations = list(_DECL_RE.finditer(source))
    bodyless = 0
    for index, match in enumerate(declarations):
        if match.group(1) not in {"theorem", "lemma"}:
            continue
        # A theorem/lemma without `:=` in its declaration block is treated as
        # bodyless. This is a coarse scan, not a parser, but it catches the
        # common placeholder shape used by generated Lean snippets.
        end = declarations[index + 1].start() if index + 1 < len(declarations) else len(source)
        chunk = source[match.start() : end]
        if ":=" not in chunk:
            bodyless += 1
    return LeanAnnotations(
        sorry_count=len(re.findall(r"\bsorry\b", source)),
        admit_count=len(re.findall(r"\badmit\b", source)),
        axiom_count=len(re.findall(r"^\s*axiom\b", source, re.MULTILINE)),
        opaque_count=len(re.findall(r"^\s*opaque\b", source, re.MULTILINE)),
        noncomputable_count=len(re.findall(r"\bnoncomputable\b", source)),
        bodyless_theorem_count=bodyless,
        import_count=len(re.findall(r"^\s*import\b", source, re.MULTILINE)),
    )


def classify_diagnostic(message: str, severity: str) -> str:
    """Classify Lean diagnostic text into benchmark categories."""
    lowered = message.lower()
    if severity == "warning":
        return "warning"
    if "unknown module prefix" in lowered or "no directory" in lowered or "import" in lowered:
        return "import"
    if "unexpected token" in lowered or "expected" in lowered and "term" in lowered:
        return "parse"
    if "failed to synthesize" in lowered or "unknown identifier" in lowered:
        return "elaboration"
    if "type mismatch" in lowered or "has type" in lowered or "application type mismatch" in lowered:
        return "type"
    if "termination" in lowered or "decreasing" in lowered:
        return "termination"
    return "other"


def _as_int(value: object) -> int | None:
    try:
        return int(str(value))
    except (TypeError, ValueError):
        return None


def _json_diagnostics(text: str) -> tuple[LeanDiagnostic, ...]:
    """Parse Lean's line-delimited `--json` diagnostics."""
    diagnostics: list[LeanDiagnostic] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or not line.startswith("{"):
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        severity = str(payload.get("severity") or "info").lower()
        message = str(payload.get("data") or payload.get("message") or payload)
        pos = payload.get("pos") if isinstance(payload.get("pos"), dict) else {}
        diagnostics.append(
            LeanDiagnostic(
                tool="lean",
                severity=severity,
                message=message,
                category=classify_diagnostic(message, severity),
                line=_as_int(pos.get("line")),
                column=_as_int(pos.get("column")),
            )
        )
    return tuple(diagnostics)


def default_lean_workspace() -> Path | None:
    """Prefer the pinned project workspace, retaining legacy global discovery."""
    for candidate in (
        Path(__file__).resolve().parents[2] / ".external-tools/mathlib-v4.20.0",
        Path.home() / "lean-workspaces" / "mathlib-v4.20-global",
        Path.home() / "lean-workspaces" / "mathlib-global",
    ):
        if any((candidate / name).is_file() for name in ("lakefile.toml", "lakefile.lean")):
            return candidate
    return None


def analyze_lean(
    text: str, *, role: Role, timeout_sec: float = 30.0,
    lean_workspace: Path | None = None, session: LeanSession | None = None,
) -> LeanAnalysis:
    """Check through a persistent session, borrowing the evaluation's worker.

    Outside an evaluation scope, pass a session to reuse it across calls; an
    unscoped call owns and closes its temporary session automatically.
    """
    source = strip_markdown_fence(text)
    workspace = lean_workspace or default_lean_workspace()
    diagnostics = ()
    exit_code = None
    found = True
    reason = ""
    owned = False
    try:
        if session is None:
            pool = current_session_pool()
            session = pool.get(workspace) if pool else LeanSession(
                workspace, header="import Mathlib\n" if workspace else ""
            )
            owned = pool is None
        elif lean_workspace is not None and session.workspace != lean_workspace.resolve():
            raise ValueError("Lean session workspace differs from requested workspace")
        result = session.check(source, timeout_sec=timeout_sec)
        diagnostics = tuple(
            LeanDiagnostic(
                tool="lean", severity={1: "error", 2: "warning", 3: "info", 4: "info"}.get(d.get("severity", 1), "error"),
                message=str(d.get("message", "")),
                category=classify_diagnostic(str(d.get("message", "")), "warning" if d.get("severity") == 2 else "error"),
                line=d.get("range", {}).get("start", {}).get("line", 0) + 1,
                column=d.get("range", {}).get("start", {}).get("character", 0),
            ) for d in result.diagnostics
        )
        exit_code = 0 if result.ok else 1
    except (FileNotFoundError, OSError, RuntimeError, TimeoutError) as exc:
        # Infrastructure failures are unavailable, never scored as bad Lean.
        found = False
        reason = f"Lean session unavailable: {exc}"
    finally:
        if owned and session is not None:
            session.exit()
    return LeanAnalysis(
        role=role, raw_text=text, source_text=source,
        declarations=extract_declarations(source), diagnostics=diagnostics,
        exit_code=exit_code, lean_found=found,
        tool_command=session.command if session else (),
        tool_workspace=str(session.workspace or "") if session else str(workspace or ""),
        skipped_reason=reason, annotations=annotations(source),
    )
