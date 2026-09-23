"""Adapter for the official GTED implementation.

The official repository is imported in-process because it exposes useful Python
helpers but expects to be run from its own checkout. The adapter contains the
path and working-directory shims needed to keep that contained.
"""

from __future__ import annotations

from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from typing import Any, Iterator
from ....processes import process_group_options, stop_process_tree, drain_stopped_process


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
    project_root = Path(__file__).resolve().parents[5]
    path = project_root / ".external-tools" / "GTED"
    return path if (path / "main.py").is_file() else None


def default_gted_lean_workspace() -> Path | None:
    """Return the shared Lean/Mathlib workspace GTED should use."""
    from vcg_benchmark.runtime import configure_local_runtime
    configure_local_runtime()
    env_path = os.environ.get("VCG_GTED_LEAN_WORKSPACE")
    if env_path:
        path = Path(env_path).expanduser()
        return path if any((path / name).is_file() for name in ("lakefile.toml", "lakefile.lean")) else None
    shared = Path.home() / "lean-workspaces" / "mathlib-v4.20-global"
    return shared if any((shared / name).is_file() for name in ("lakefile.toml", "lakefile.lean")) else None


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
    lake = shutil.which("lake")
    if lake is None:
        return None
    import tempfile
    wrapper = Path(os.environ.get("VCG_LAKE_SERVE_WRAPPER", str(Path(tempfile.gettempdir()) / "vcg-benchmark-gted-lake-serve")))
    wrapper.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        wrapper = wrapper.with_suffix(".cmd")
        # GTED invokes this command with only --server. Lake supplies the project
        # environment and receives LSP over stdin/stdout directly.
        wrapper.write_text(f'@echo off\n"{lake}" serve\n', encoding="utf-8")
        return str(wrapper)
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


def _configure_gted_hover_timeouts(hover_module: Any) -> None:
    """Raise hard-coded upstream LSP waits without modifying the GTED checkout."""
    extractor = hover_module.HoverExtractor
    if getattr(extractor, "_vcg_long_timeouts", False):
        return
    timeout_sec = float(os.environ.get("VCG_GTED_INTERNAL_TIMEOUT_SEC", "600"))
    original_init = extractor.__init__
    original_request = extractor._lsp_request_and_wait

    class LongWaitEvent:
        def __init__(self, event: Any) -> None:
            self._event = event

        def set(self) -> None:
            self._event.set()

        def clear(self) -> None:
            self._event.clear()

        def wait(self, timeout: float | None = None) -> bool:
            return self._event.wait(timeout=max(timeout or 0.0, timeout_sec))

    def init_with_long_waits(self: Any, *args: Any, **kwargs: Any) -> None:
        original_init(self, *args, **kwargs)
        self.diagnostics_event = LongWaitEvent(self.diagnostics_event)

    def request_with_long_wait(
        self: Any, request: dict[str, Any], timeout: float = 3.0
    ) -> Any:
        return original_request(self, request, timeout=max(timeout, timeout_sec))

    extractor.__init__ = init_with_long_waits
    extractor._lsp_request_and_wait = request_with_long_wait
    extractor._vcg_long_timeouts = True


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
            try:
                import src.hover as hover_module  # type: ignore[import-not-found]
            except ImportError:
                hover_module = None

            _configure_gted_runtime(utils)
            if hover_module is not None:
                _configure_gted_hover_timeouts(hover_module)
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
            try:
                import src.hover as hover_module  # type: ignore[import-not-found]
            except ImportError:
                hover_module = None
            from src.opter import OPTSimilarer  # type: ignore[import-not-found]

            _configure_gted_runtime(utils)
            if hover_module is not None:
                _configure_gted_hover_timeouts(hover_module)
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


class GTEDBatchScorer:
    """Own one upstream hover-extractor pool for a sequence of GTED batches."""

    def __init__(self) -> None:
        self._repo: Path | None = None
        self._old_cwd: Path | None = None
        self._old_path: list[str] | None = None
        self._pool: Any = None
        self._modules: dict[str, Any] = {}
        self._tree_cache: OrderedDict[
            tuple[str, str], tuple[str, Any, GTEDStatementProjection]
        ] = OrderedDict()
        self._reference_cache_size = max(
            1, int(os.environ.get("VCG_GTED_REFERENCE_CACHE_SIZE", "256"))
        )

    def __enter__(self) -> "GTEDBatchScorer":
        repo = default_gted_repo()
        if repo is None:
            raise RuntimeError("missing_gted_repository")
        self._repo = repo
        self._old_cwd = Path.cwd()
        self._old_path = list(sys.path)
        sys.path.insert(0, str(repo))
        os.chdir(repo)
        import utils  # type: ignore[import-not-found]
        import src.hover as hover_module  # type: ignore[import-not-found]
        from src.hover import ExtractorPool, HoverProcessor, HoverRewriter  # type: ignore[import-not-found]
        from src.opter import OPTBuilder, OPTSimilarer  # type: ignore[import-not-found]
        from src.parser import Reorganizer  # type: ignore[import-not-found]

        _configure_gted_runtime(utils)
        _configure_gted_hover_timeouts(hover_module)
        self._modules = {
            "processor": HoverProcessor(),
            "rewriter": HoverRewriter(),
            "reorganizer": Reorganizer(),
            "builder": OPTBuilder(),
            "similarer": OPTSimilarer(),
        }
        self._pool = ExtractorPool(
            num_workers=utils.NUM_SERVERS,
            lean_bin=utils.LEAN_PATH,
            mathlib_path=utils.MATHLIB_PATH,
            desc="GTED batch",
        )
        self._pool.__enter__()
        return self

    def __exit__(self, *_exc: object) -> None:
        try:
            if self._pool is not None:
                self._pool.__exit__(None, None, None)
        finally:
            self._pool = None
            if self._old_cwd is not None:
                os.chdir(self._old_cwd)
            if self._old_path is not None:
                sys.path[:] = self._old_path

    def _build_missing(
        self, artifacts: list[tuple[str, str, GTEDStatementProjection]]
    ) -> None:
        missing = [
            item for item in artifacts if (item[0], item[1]) not in self._tree_cache
        ]
        if not missing:
            return
        snippets = [f"{projection.header}\n{projection.theorem}" for _, _, projection in missing]
        extracted = self._pool.process_all(snippets, [None] * len(snippets))
        normalized: list[str] = []
        for result in extracted:
            rewritten = self._modules["rewriter"].rewrite(result)
            normalized.append(self._modules["reorganizer"].reorganize_statement(rewritten))
        opt_snippets = [
            f"{projection.header}\n{standardized}"
            for (_, _, projection), standardized in zip(missing, normalized)
        ]
        opt_extracted = self._pool.process_all(opt_snippets, [None] * len(opt_snippets))
        for (source, name, projection), standardized, result in zip(
            missing, normalized, opt_extracted
        ):
            processed = self._modules["processor"].process(result, None)
            tree = self._modules["builder"].build(
                processed, None, "", projection.theorem, standardized
            )
            self._tree_cache[(source, name)] = (standardized, tree, projection)

    def score_many(self, pairs: list[tuple[str, str]]) -> list[GTEDResult]:
        """Score a batch, caching reference trees and reusing Lean servers."""
        prepared: list[
            tuple[str, str, GTEDStatementProjection, GTEDStatementProjection] | GTEDResult
        ] = []
        artifacts: list[tuple[str, str, GTEDStatementProjection]] = []
        for reference, prediction in pairs:
            ref_projection = project_gted_statement(reference, theorem_name="gted_reference")
            if not ref_projection.available:
                prepared.append(
                    GTEDResult(
                        False, {}, f"gted_reference_projection_error:{ref_projection.reason}"
                    )
                )
                continue
            pred_projection = project_gted_statement(prediction, theorem_name="gted_prediction")
            if not pred_projection.available:
                prepared.append(
                    GTEDResult(
                        False, {}, f"gted_prediction_projection_error:{pred_projection.reason}"
                    )
                )
                continue
            prepared.append((reference, prediction, ref_projection, pred_projection))
            artifacts.extend(
                [
                    (reference, "gted_reference", ref_projection),
                    (prediction, "gted_prediction", pred_projection),
                ]
            )
        try:
            self._build_missing(artifacts)
        except Exception as exc:
            reason = (
                "gted_no_hover_data:Lean LSP returned no hover ranges for GTED OPT extraction"
                if isinstance(exc, IndexError) and "list index out of range" in str(exc)
                else f"gted_library_error:{type(exc).__name__}:{exc}"
            )
            return [
                item if isinstance(item, GTEDResult) else GTEDResult(False, {}, reason)
                for item in prepared
            ]
        results: list[GTEDResult] = []
        for item in prepared:
            if isinstance(item, GTEDResult):
                results.append(item)
                continue
            reference, prediction, ref_projection, pred_projection = item
            normalized_reference, ref_tree, _ = self._tree_cache[
                (reference, "gted_reference")
            ]
            normalized_prediction, pred_tree, _ = self._tree_cache[
                (prediction, "gted_prediction")
            ]
            raw = self._modules["similarer"].similarer(data_a=ref_tree, data_b=pred_tree)
            similarity = raw.get("similarity", raw.get("score", raw.get("ted_similarity")))
            results.append(
                GTEDResult(
                    True,
                    {
                        "similarity": similarity,
                        "distance": raw.get("distance", raw.get("ted", raw.get("edit_distance"))),
                        "raw": raw,
                        "normalized_reference": normalized_reference,
                        "normalized_prediction": normalized_prediction,
                        "reference_projection": {
                            "source_kind": ref_projection.source_kind,
                            "source_name": ref_projection.source_name,
                            "selection": ref_projection.selection,
                        },
                        "prediction_projection": {
                            "source_kind": pred_projection.source_kind,
                            "source_name": pred_projection.source_name,
                            "selection": pred_projection.selection,
                        },
                    },
                )
            )
            self._tree_cache.pop((prediction, "gted_prediction"), None)
            reference_key = (reference, "gted_reference")
            self._tree_cache.move_to_end(reference_key)
            reference_keys = [
                key for key in self._tree_cache if key[1] == "gted_reference"
            ]
            while len(reference_keys) > self._reference_cache_size:
                self._tree_cache.pop(reference_keys.pop(0), None)
        return results


def run_gted_library(reference: str, prediction: str, *, timeout_sec: float = 30.0) -> GTEDResult:
    """Run GTED in an isolated process with a hard wall-clock timeout."""
    repo = default_gted_repo()
    if repo is None:
        return GTEDResult(False, {}, "missing_gted_repository")
    payload = json.dumps({"reference": reference, "prediction": prediction})
    proc = subprocess.Popen(
        [sys.executable, "-m", "vcg_benchmark.metrics.lean.adapters.gted_worker"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        **process_group_options(),
    )
    try:
        stdout, stderr = proc.communicate(payload, timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        stop_process_tree(proc)
        drain_stopped_process(proc)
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
