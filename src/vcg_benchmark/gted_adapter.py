"""Adapter for the official GTED implementation.

The official repository is imported in-process because it exposes useful Python
helpers but expects to be run from its own checkout. The adapter contains the
path and working-directory shims needed to keep that contained.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import json
import os
import re
import signal
import shutil
import stat
import subprocess
import sys
from typing import Any, Iterator


@dataclass(frozen=True)
class GTEDResult:
    """Normalized GTED availability and metric payload."""

    available: bool
    metrics: dict[str, Any]
    reason: str = ""


@dataclass(frozen=True)
class GTEDNormalizationResult:
    """Result of GTED theorem rewriting plus variable expansion."""

    available: bool
    normalized: str | None = None
    reason: str = ""


@dataclass(frozen=True)
class GTEDStatementProjection:
    """A single theorem statement plus the Lean context needed to elaborate it."""

    available: bool
    header: str = ""
    theorem: str = ""
    source_kind: str = ""
    source_name: str = ""
    selection: str = ""
    reason: str = ""


_DECLARATION_START = re.compile(
    r"(?m)^(?P<indent>[ \t]*)(?P<kind>def|theorem|lemma|example)\s+"
    r"(?P<name>[^\s(:{\[]+)"
)


def _strip_markdown_fence(source: str) -> str:
    source = source.strip()
    match = re.fullmatch(r"```(?:lean4?|Lean4?)?\s*\n(.*)\n```", source, re.DOTALL)
    return match.group(1).strip() if match else source


def _top_level_colons(text: str) -> list[int]:
    """Return colon offsets outside Lean binder delimiters and comments/strings."""
    offsets: list[int] = []
    stack: list[str] = []
    pairs = {")": "(", "]": "[", "}": "{"}
    index = 0
    block_comment_depth = 0
    in_string = False
    while index < len(text):
        pair = text[index : index + 2]
        char = text[index]
        if block_comment_depth:
            if pair == "/-":
                block_comment_depth += 1
                index += 2
                continue
            if pair == "-/":
                block_comment_depth -= 1
                index += 2
                continue
            index += 1
            continue
        if in_string:
            if char == "\\":
                index += 2
                continue
            if char == '"':
                in_string = False
            index += 1
            continue
        if pair == "/-":
            block_comment_depth = 1
            index += 2
            continue
        if pair == "--":
            newline = text.find("\n", index + 2)
            index = len(text) if newline < 0 else newline + 1
            continue
        if char == '"':
            in_string = True
        elif char in "([{":
            stack.append(char)
        elif char in pairs:
            if stack and stack[-1] == pairs[char]:
                stack.pop()
        elif char == ":" and not stack:
            offsets.append(index)
        index += 1
    return offsets


def _split_implementation(declaration: str) -> tuple[str, str] | None:
    """Split a declaration at its top-level ``:=`` without parsing term internals."""
    stack: list[str] = []
    pairs = {")": "(", "]": "[", "}": "{"}
    index = 0
    block_comment_depth = 0
    in_string = False
    while index < len(declaration) - 1:
        pair = declaration[index : index + 2]
        char = declaration[index]
        if block_comment_depth:
            if pair == "/-":
                block_comment_depth += 1
                index += 2
                continue
            if pair == "-/":
                block_comment_depth -= 1
                index += 2
                continue
            index += 1
            continue
        if in_string:
            if char == "\\":
                index += 2
                continue
            if char == '"':
                in_string = False
            index += 1
            continue
        if pair == "/-":
            block_comment_depth = 1
            index += 2
            continue
        if pair == "--":
            newline = declaration.find("\n", index + 2)
            index = len(declaration) if newline < 0 else newline + 1
            continue
        if char == '"':
            in_string = True
        elif char in "([{":
            stack.append(char)
        elif char in pairs:
            if stack and stack[-1] == pairs[char]:
                stack.pop()
        elif pair == ":=" and not stack:
            return declaration[:index].rstrip(), declaration[index + 2 :].strip()
        index += 1
    return None


def project_gted_statement(source: str, *, theorem_name: str) -> GTEDStatementProjection:
    """Deterministically project a SpecGen artifact to one proposition theorem.

    Selection order is explicit: a declaration named ``problem_spec``; otherwise
    the last theorem/lemma/example; otherwise the sole definition. Definitions
    with an explicit result type other than ``Prop`` are rejected. This prevents
    GTED from silently turning a program-valued definition into a tiny tree for
    only its return type.
    """
    source = _strip_markdown_fence(source)
    matches = [match for match in _DECLARATION_START.finditer(source) if not match.group("indent")]
    if not matches:
        return GTEDStatementProjection(False, reason="missing_top_level_declaration")

    named = [match for match in matches if match.group("name") == "problem_spec"]
    if len(named) > 1:
        return GTEDStatementProjection(False, reason="ambiguous_problem_spec_declaration")
    if named:
        selected = named[0]
        selection = "named_problem_spec"
    else:
        propositions = [
            match for match in matches if match.group("kind") in {"theorem", "lemma", "example"}
        ]
        if propositions:
            selected = propositions[-1]
            selection = "last_proposition_declaration"
        elif len(matches) == 1 and matches[0].group("kind") == "def":
            selected = matches[0]
            selection = "sole_definition"
        else:
            return GTEDStatementProjection(False, reason="ambiguous_definition_only_artifact")

    selected_index = matches.index(selected)
    end = matches[selected_index + 1].start() if selected_index + 1 < len(matches) else len(source)
    declaration = source[selected.start() : end].strip()
    split = _split_implementation(declaration)
    kind = selected.group("kind")
    source_name = selected.group("name")
    if kind in {"theorem", "lemma", "example"}:
        signature = split[0] if split else declaration.rstrip()
        signature = re.sub(
            rf"^\s*(?:theorem|lemma|example)\s+{re.escape(source_name)}",
            f"theorem {theorem_name}",
            signature,
            count=1,
        )
        theorem = f"{signature} := by sorry"
    else:
        if split is None:
            return GTEDStatementProjection(False, reason="definition_has_no_body")
        signature, body = split
        prefix_match = re.match(
            rf"^\s*def\s+{re.escape(source_name)}(?P<binders>.*)$",
            signature,
            re.DOTALL,
        )
        if prefix_match is None:
            return GTEDStatementProjection(False, reason="malformed_definition_signature")
        binders = prefix_match.group("binders").rstrip()
        colons = _top_level_colons(binders)
        if colons:
            result_type = binders[colons[-1] + 1 :].strip()
            if result_type != "Prop":
                return GTEDStatementProjection(
                    False, reason=f"definition_result_is_not_prop:{result_type[:120]}"
                )
            binders = binders[: colons[-1]].rstrip()
        theorem = f"theorem {theorem_name}{binders} : ({body}) := by sorry"

    context = source[: selected.start()].strip()
    header_lines = ["import Mathlib"]
    if context:
        context = re.sub(r"(?m)^\s*import\s+Mathlib\s*$", "", context).strip()
        if context:
            header_lines.append(context)
    return GTEDStatementProjection(
        True,
        header="\n\n".join(header_lines),
        theorem=theorem,
        source_kind=kind,
        source_name=source_name,
        selection=selection,
    )


def default_gted_repo() -> Path | None:
    """Return the local official GTED checkout if present."""
    env_path = os.environ.get("VCG_GTED_REPO")
    if env_path:
        path = Path(env_path).expanduser()
        return path if path.exists() else None
    project_root = Path(__file__).resolve().parents[2]
    path = project_root / ".external-tools" / "GTED"
    return path if (path / "main.py").is_file() else None


def default_gted_lean_workspace() -> Path | None:
    """Return the shared Lean/Mathlib workspace GTED should use."""
    env_path = os.environ.get("VCG_GTED_LEAN_WORKSPACE")
    if env_path:
        path = Path(env_path).expanduser()
        return path if (path / "lakefile.toml").is_file() else None
    shared = Path.home() / "lean-workspaces" / "mathlib-v4.20-global"
    return shared if (shared / "lakefile.toml").is_file() else None


@contextmanager
def _import_context(repo: Path) -> Iterator[None]:
    """Temporarily import modules as if execution started in the GTED repo."""
    old_path = list(sys.path)
    old_cwd = Path.cwd()
    sys.path.insert(0, str(repo))
    os.chdir(repo)
    try:
        yield
    finally:
        os.chdir(old_cwd)
        sys.path[:] = old_path


def _lake_serve_wrapper(workspace: Path) -> str | None:
    """Create a small wrapper matching GTED's expected Lean server command."""
    if shutil.which("lake") is None:
        return None
    wrapper = Path(os.environ.get("VCG_LAKE_SERVE_WRAPPER", "/tmp/vcg-benchmark-gted-lake-serve"))
    wrapper.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "--server" ]; then shift; fi\n'
        'exec lake serve -- "$@"\n',
        encoding="utf-8",
    )
    wrapper.chmod(wrapper.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return str(wrapper)


def _configure_gted_runtime(utils: Any) -> None:
    lean = shutil.which("lean")
    workspace = default_gted_lean_workspace()
    lake_server = _lake_serve_wrapper(workspace) if workspace is not None else None
    if lake_server:
        utils.LEAN_PATH = lake_server
    elif lean:
        utils.LEAN_PATH = lean
    if workspace is not None:
        utils.MATHLIB_PATH = str(workspace)
    # A comparison always contains two artifacts. Two workers let the official
    # character-by-character LSP extraction run in parallel without starting
    # the upstream default of ten heavyweight Mathlib servers.
    utils.NUM_SERVERS = int(os.environ.get("VCG_GTED_NUM_SERVERS", "2"))


def standardize_lean_with_gted(source: str) -> GTEDNormalizationResult:
    """Run GTED's official normalization stage on one Lean statement.

    This is Section 3.1 of the paper in library form: theorem rewriting via
    Lean LSP hover information, followed by GTED's variable/declaration
    expansion through ``Reorganizer``.
    """
    repo = default_gted_repo()
    if repo is None:
        return GTEDNormalizationResult(False, None, "missing_gted_repository")
    projection = project_gted_statement(source, theorem_name="gted_statement")
    if not projection.available:
        return GTEDNormalizationResult(False, None, f"gted_projection_error:{projection.reason}")
    try:
        with _import_context(repo):
            import utils  # type: ignore[import-not-found]

            _configure_gted_runtime(utils)
            result = utils.syntax_standardization([projection.header], [projection.theorem])
    except Exception as exc:
        if isinstance(exc, IndexError) and "list index out of range" in str(exc):
            return GTEDNormalizationResult(
                False,
                None,
                "gted_no_hover_data:Lean LSP returned no hover ranges for theorem rewriting",
            )
        return GTEDNormalizationResult(
            False,
            None,
            f"gted_normalization_error:{type(exc).__name__}:{exc}",
        )
    if not result or not isinstance(result[0], str) or not result[0].strip():
        return GTEDNormalizationResult(False, None, "gted_empty_normalization_result")
    return GTEDNormalizationResult(True, result[0])


def _run_gted_library_in_process(reference: str, prediction: str) -> GTEDResult:
    """Run GTED in the current process; called only by the isolated worker."""
    repo = default_gted_repo()
    if repo is None:
        return GTEDResult(False, {}, "missing_gted_repository")
    reference_projection = project_gted_statement(reference, theorem_name="gted_reference")
    if not reference_projection.available:
        return GTEDResult(
            False, {}, f"gted_reference_projection_error:{reference_projection.reason}"
        )
    prediction_projection = project_gted_statement(prediction, theorem_name="gted_prediction")
    if not prediction_projection.available:
        return GTEDResult(
            False, {}, f"gted_prediction_projection_error:{prediction_projection.reason}"
        )
    try:
        with _import_context(repo):
            import utils  # type: ignore[import-not-found]
            from src.opter import OPTSimilarer  # type: ignore[import-not-found]

            _configure_gted_runtime(utils)
            normalized_reference, normalized_prediction = utils.syntax_standardization(
                [reference_projection.header, prediction_projection.header],
                [reference_projection.theorem, prediction_projection.theorem],
            )

            # GTED compares OPT trees extracted through its Lean/LSP pipeline.
            # Empty names are sufficient here because SpecGen only needs source
            # text similarity, not problem metadata from the GTED dataset.
            label_tree_result, predict_tree_result = utils.build_opt(
                [reference_projection.header, prediction_projection.header],
                ["", ""],
                [reference_projection.theorem, prediction_projection.theorem],
                [normalized_reference, normalized_prediction],
                extract_path=None,
                processed_path=None,
                opt_path=None,
                png_path=None,
            )
            raw = OPTSimilarer().similarer(data_a=label_tree_result, data_b=predict_tree_result)
    except Exception as exc:
        if isinstance(exc, IndexError) and "list index out of range" in str(exc):
            return GTEDResult(
                False,
                {},
                "gted_no_hover_data:Lean LSP returned no hover ranges for GTED OPT extraction",
            )
        return GTEDResult(False, {}, f"gted_library_error:{type(exc).__name__}:{exc}")
    if not raw:
        return GTEDResult(False, {}, "gted_empty_result")
    similarity = raw.get("similarity", raw.get("score", raw.get("ted_similarity")))
    distance = raw.get("distance", raw.get("ted", raw.get("edit_distance")))
    return GTEDResult(
        True,
        {
            "similarity": similarity,
            "distance": distance,
            "raw": raw,
            "normalized_reference": normalized_reference,
            "normalized_prediction": normalized_prediction,
            "reference_projection": {
                "header": reference_projection.header,
                "theorem": reference_projection.theorem,
                "source_kind": reference_projection.source_kind,
                "source_name": reference_projection.source_name,
                "selection": reference_projection.selection,
            },
            "prediction_projection": {
                "header": prediction_projection.header,
                "theorem": prediction_projection.theorem,
                "source_kind": prediction_projection.source_kind,
                "source_name": prediction_projection.source_name,
                "selection": prediction_projection.selection,
            },
        },
    )


def run_gted_library(reference: str, prediction: str, *, timeout_sec: float = 30.0) -> GTEDResult:
    """Run GTED in an isolated process with a hard wall-clock timeout."""
    repo = default_gted_repo()
    if repo is None:
        return GTEDResult(False, {}, "missing_gted_repository")
    payload = json.dumps({"reference": reference, "prediction": prediction})
    proc = subprocess.Popen(
        [sys.executable, "-m", "vcg_benchmark.gted_worker"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        stdout, stderr = proc.communicate(payload, timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        return GTEDResult(False, {}, f"timeout_after_{timeout_sec:g}_sec")
    if proc.returncode != 0:
        reason = (stderr or stdout or f"exit_code:{proc.returncode}").strip()
        return GTEDResult(False, {}, f"gted_worker_error:{reason[-500:]}")
    try:
        result = json.loads(stdout)
    except json.JSONDecodeError:
        return GTEDResult(False, {}, "gted_worker_malformed_json")
    if not isinstance(result, dict):
        return GTEDResult(False, {}, "gted_worker_json_not_object")
    return GTEDResult(
        bool(result.get("available")),
        result.get("metrics") if isinstance(result.get("metrics"), dict) else {},
        str(result.get("reason", "")),
    )
