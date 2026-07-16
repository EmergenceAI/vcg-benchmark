"""Lean checking, extraction, and diagnostics for SpecGen artifacts.

This mirrors `dafny.py` for Lean: run the language tool when available, collect
diagnostics, and extract coarse declaration/placeholder signals. It prefers a
shared Mathlib Lake workspace when one exists so imports resolve consistently.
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
    """Return the reusable global Mathlib workspace, when present."""
    for candidate in (
        Path.home() / "lean-workspaces" / "mathlib-v4.20-global",
        Path.home() / "lean-workspaces" / "mathlib-global",
    ):
        if (candidate / "lakefile.toml").is_file():
            return candidate
    return None


def _lean_command(path: Path, lean_workspace: Path | None) -> tuple[list[str], Path | None]:
    """Return the best available command for checking one Lean file."""
    lake = shutil.which("lake")
    if lean_workspace is not None and lake:
        return [lake, "env", "lean", "--json", str(path)], lean_workspace
    lean = shutil.which("lean")
    if lean:
        return [lean, "--json", str(path)], None
    return [], None


def analyze_lean(
    text: str,
    *,
    role: Role,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
) -> LeanAnalysis:
    """Run Lean where available and extract static facts.

    When a Lean workspace is available, runs `lake env lean --json` from that
    workspace so imports such as `Mathlib` resolve through the shared Lake
    environment. Otherwise falls back to bare `lean --json`.
    """
    source = strip_markdown_fence(text)
    declarations = extract_declarations(source)
    ann = annotations(source)
    workspace = lean_workspace or default_lean_workspace()
    # Explicit configuration is part of the evaluation environment. Never
    # silently substitute bare Lean when the requested workspace is invalid.
    if lean_workspace is not None and not (lean_workspace / "lakefile.toml").is_file():
        return LeanAnalysis(
            role=role,
            raw_text=text,
            source_text=source,
            declarations=declarations,
            diagnostics=(),
            exit_code=None,
            lean_found=False,
            skipped_reason=f"invalid Lean workspace: {lean_workspace}",
            annotations=ann,
        )
    if lean_workspace is not None and not shutil.which("lake"):
        return LeanAnalysis(
            role=role,
            raw_text=text,
            source_text=source,
            declarations=declarations,
            diagnostics=(),
            exit_code=None,
            lean_found=False,
            skipped_reason="lake not found for explicit Lean workspace",
            annotations=ann,
        )
    # Auto-discovery is opportunistic; if its prerequisites disappear, bare
    # Lean remains the documented default path.
    if lean_workspace is None and workspace is not None and not (workspace / "lakefile.toml").is_file():
        workspace = None
    if lean_workspace is None and workspace is not None and not shutil.which("lake"):
        workspace = None
    if not shutil.which("lean") and not (workspace is not None and shutil.which("lake")):
        return LeanAnalysis(
            role=role,
            raw_text=text,
            source_text=source,
            declarations=declarations,
            diagnostics=(),
            exit_code=None,
            lean_found=False,
            skipped_reason="lean/lake not found",
            annotations=ann,
        )

    # Lean also checks files, not stdin. A temp file keeps agent output isolated
    # and avoids polluting any Lake workspace used for imports.
    with tempfile.TemporaryDirectory(prefix="vcg-lean-") as tmp:
        path = Path(tmp) / "Artifact.lean"
        path.write_text(source + ("\n" if source and not source.endswith("\n") else ""), encoding="utf-8")
        cmd, cwd = _lean_command(path, workspace)
        if not cmd:
            return LeanAnalysis(
                role=role,
                raw_text=text,
                source_text=source,
                declarations=declarations,
                diagnostics=(),
                exit_code=None,
                lean_found=False,
                skipped_reason="lean/lake not found",
                annotations=ann,
            )
        try:
            proc = subprocess.run(
                cmd,
                cwd=cwd,
                text=True,
                capture_output=True,
                timeout=timeout_sec,
                check=False,
            )
        except subprocess.TimeoutExpired:
            diagnostic = LeanDiagnostic(
                tool="lean",
                severity="error",
                message=f"timed out after {timeout_sec} seconds",
                category="other",
            )
            return LeanAnalysis(
                role=role,
                raw_text=text,
                source_text=source,
                declarations=declarations,
                diagnostics=(diagnostic,),
                exit_code=None,
                lean_found=True,
                tool_command=tuple(cmd),
                tool_workspace=str(cwd or ""),
                annotations=ann,
            )

    diagnostics = list(_json_diagnostics(proc.stdout))
    if proc.stderr.strip():
        diagnostics.extend(_json_diagnostics(proc.stderr))
    if proc.returncode != 0 and not any(diag.severity == "error" for diag in diagnostics):
        message = (proc.stderr or proc.stdout).strip()[-4000:]
        diagnostics.append(
            LeanDiagnostic(
                tool="lean",
                severity="error",
                message=message,
                category=classify_diagnostic(message, "error"),
            )
        )
    return LeanAnalysis(
        role=role,
        raw_text=text,
        source_text=source,
        declarations=declarations,
        diagnostics=tuple(diagnostics),
        exit_code=proc.returncode,
        lean_found=True,
        annotations=ann,
        tool_command=tuple(cmd),
        tool_workspace=str(cwd or ""),
    )
