"""Adapter for LeanInteract's reference BEq+ implementation."""

from __future__ import annotations

from dataclasses import dataclass
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import types
from typing import Any

from .lean import default_lean_workspace, normalize_text, strip_markdown_fence


@dataclass(frozen=True)
class BEqPlusResult:
    available: bool
    metrics: dict[str, Any]
    reason: str = ""


def default_leaninteract_repo() -> Path | None:
    """Return the configured or conventional LeanInteract checkout."""
    configured = os.environ.get("VCG_LEANINTERACT_REPO")
    if configured:
        path = Path(configured).expanduser()
        return path if path.is_dir() else None
    path = Path(__file__).resolve().parents[2] / ".external-tools" / "LeanInteract"
    return path if path.is_dir() else None


def _load_upstream_beq_plus(repo: Path):
    """Load the upstream example while stubbing its unused report imports."""
    path = repo / "examples" / "beq_plus.py"
    if not path.is_file():
        raise FileNotFoundError(path)
    temporary: dict[str, types.ModuleType] = {}
    missing = object()
    sklearn_metrics_attr: object = missing
    if "datasets" not in sys.modules:
        temporary["datasets"] = types.ModuleType("datasets")
        setattr(temporary["datasets"], "load_dataset", lambda *args, **kwargs: None)
    if "sklearn" not in sys.modules:
        temporary["sklearn"] = types.ModuleType("sklearn")
    if "sklearn.metrics" not in sys.modules:
        metrics_module = types.ModuleType("sklearn.metrics")
        for name in ("accuracy_score", "f1_score", "precision_score", "recall_score"):
            setattr(metrics_module, name, lambda *args, **kwargs: 0.0)
        temporary["sklearn.metrics"] = metrics_module
    for name, module in temporary.items():
        sys.modules[name] = module
    if "sklearn.metrics" in temporary:
        sklearn_metrics_attr = getattr(sys.modules["sklearn"], "metrics", missing)
        setattr(sys.modules["sklearn"], "metrics", sys.modules["sklearn.metrics"])
    try:
        spec = importlib.util.spec_from_file_location("vcg_upstream_leaninteract_beq_plus", path)
        if spec is None or spec.loader is None:
            raise ImportError(f"unable to load {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.beq_plus
    finally:
        if "sklearn.metrics" in temporary and "sklearn" not in temporary:
            if sklearn_metrics_attr is missing:
                delattr(sys.modules["sklearn"], "metrics")
            else:
                setattr(sys.modules["sklearn"], "metrics", sklearn_metrics_attr)
        for name in temporary:
            sys.modules.pop(name, None)


def _split_context(source: str) -> tuple[str, str]:
    source = strip_markdown_fence(source).strip()
    matches = list(re.finditer(r"(?m)^\s*(?:theorem|lemma|example|def)\s+", source))
    if not matches:
        raise ValueError("missing_supported_declaration")
    problem_spec = re.search(r"(?m)^\s*def\s+problem_spec\b", source)
    match = problem_spec or matches[-1]
    return source[: match.start()].strip(), source[match.start() :].strip()


def _as_theorem(source: str, name: str) -> tuple[str, str]:
    """Convert an outer proposition-valued definition to a BEq+ theorem."""
    from lean_interact.utils import split_implementation

    context, declaration = _split_context(source)
    if re.match(r"^\s*(?:theorem|lemma|example)\s+", declaration):
        return context, declaration
    match = re.match(r"^\s*def\s+([^\s(:{\[]+)", declaration)
    if match is None:
        raise ValueError("unsupported_declaration_kind")
    implementation = split_implementation(declaration)
    if implementation is None:
        raise ValueError("definition_has_no_body")
    signature = declaration[:implementation]
    body = declaration[implementation + 2 :].strip()
    signature = re.sub(r"^\s*def\s+[^\s(:{\[]+", f"theorem {name}", signature, count=1)
    return context, f"{signature} : {body} :="


def _merged_header(reference_context: str, prediction_context: str) -> str:
    lines = ["import Mathlib"]
    seen = {"import Mathlib"}
    for context in (reference_context, prediction_context):
        for line in context.splitlines():
            stripped = line.strip()
            if stripped and stripped not in seen:
                lines.append(line)
                seen.add(stripped)
    return "\n".join(lines)


def _run_leaninteract_beq_plus_in_process(
    reference: str,
    prediction: str,
    *,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
) -> BEqPlusResult:
    """Run BEq+ in the current process; called only by the worker."""
    repo = default_leaninteract_repo()
    if repo is None:
        return BEqPlusResult(False, {}, "missing_leaninteract_repository")
    workspace = lean_workspace or default_lean_workspace()
    if workspace is None:
        return BEqPlusResult(False, {}, "missing_lean_mathlib_workspace")
    try:
        from lean_interact import AutoLeanServer, LeanREPLConfig, LocalProject

        ref_context, ref_theorem = _as_theorem(reference, "reference_spec")
        pred_context, pred_theorem = _as_theorem(prediction, "prediction_spec")
        upstream_beq_plus = _load_upstream_beq_plus(repo)
        # The shared workspace is prebuilt. Auto-building here is both
        # redundant and writes a lock file next to the workspace on every row.
        config = LeanREPLConfig(project=LocalProject(directory=workspace, auto_build=False), verbose=False)
        server = AutoLeanServer(config=config)
        try:
            # BEq+ can make up to ten Lean proof attempts (five in each
            # direction). Keep their aggregate budget inside the worker's
            # wall-clock deadline while reserving startup time for Mathlib.
            proof_timeout = (
                max(1, int(timeout_sec))
                if timeout_sec < 60
                else max(5, min(60, int((timeout_sec - 30) / 10)))
            )
            equivalent = upstream_beq_plus(
                ref_theorem,
                pred_theorem,
                _merged_header(ref_context, pred_context),
                server,
                timeout_per_proof=proof_timeout,
                verbose=False,
            )
        finally:
            kill = getattr(server, "kill", None)
            if callable(kill):
                kill()
    except Exception as exc:
        reason = f"beq_plus_library_error:{type(exc).__name__}:{exc}"
        return BEqPlusResult(False, {}, reason[:1000])
    score = 1.0 if equivalent else 0.0
    return BEqPlusResult(
        True,
        {"score": score, "equivalent": bool(equivalent), "implementation": "LeanInteract"},
    )


class PersistentBEqPlusScorer:
    """Reuse one LeanInteract server across many BEq+ comparisons."""

    def __init__(
        self,
        *,
        timeout_sec: float = 180.0,
        lean_workspace: Path | None = None,
    ) -> None:
        self.timeout_sec = timeout_sec
        self.lean_workspace = lean_workspace or default_lean_workspace()
        self._server: Any = None
        self._beq_plus: Any = None

    def __enter__(self) -> "PersistentBEqPlusScorer":
        repo = default_leaninteract_repo()
        if repo is None:
            raise RuntimeError("missing_leaninteract_repository")
        if self.lean_workspace is None:
            raise RuntimeError("missing_lean_mathlib_workspace")
        from lean_interact import AutoLeanServer, LeanREPLConfig, LocalProject

        self._beq_plus = _load_upstream_beq_plus(repo)
        config = LeanREPLConfig(
            project=LocalProject(directory=self.lean_workspace, auto_build=False),
            verbose=False,
        )
        self._server = AutoLeanServer(config=config)
        return self

    def __exit__(self, *_exc: object) -> None:
        if self._server is not None:
            kill = getattr(self._server, "kill", None)
            if callable(kill):
                kill()
        self._server = None

    def score(self, reference: str, prediction: str) -> BEqPlusResult:
        """Score one pair while retaining the server for subsequent pairs."""
        if normalize_text(reference) == normalize_text(prediction):
            return BEqPlusResult(
                True,
                {"score": 1.0, "equivalent": True, "implementation": "exact_normalized_match"},
            )
        if self._server is None or self._beq_plus is None:
            return BEqPlusResult(False, {}, "persistent_beq_scorer_not_started")
        try:
            ref_context, ref_theorem = _as_theorem(reference, "reference_spec")
            pred_context, pred_theorem = _as_theorem(prediction, "prediction_spec")
            proof_timeout = (
                max(1, int(self.timeout_sec))
                if self.timeout_sec < 60
                else max(5, min(60, int((self.timeout_sec - 30) / 10)))
            )
            equivalent = self._beq_plus(
                ref_theorem,
                pred_theorem,
                _merged_header(ref_context, pred_context),
                self._server,
                timeout_per_proof=proof_timeout,
                verbose=False,
            )
        except Exception as exc:
            return BEqPlusResult(
                False,
                {},
                f"beq_plus_library_error:{type(exc).__name__}:{exc}"[:1000],
            )
        score = 1.0 if equivalent else 0.0
        return BEqPlusResult(
            True,
            {"score": score, "equivalent": bool(equivalent), "implementation": "LeanInteract"},
        )


def run_leaninteract_beq_plus(
    reference: str,
    prediction: str,
    *,
    timeout_sec: float = 30.0,
    lean_workspace: Path | None = None,
) -> BEqPlusResult:
    """Run BEq+ in an isolated process with a hard wall-clock timeout."""
    # This is a proof, not a heuristic fallback: normalized identical
    # declarations are necessarily bidirectionally equivalent. It also avoids
    # false negatives when LeanInteract's tactic search times out on identity.
    if normalize_text(reference) == normalize_text(prediction):
        return BEqPlusResult(
            True,
            {"score": 1.0, "equivalent": True, "implementation": "exact_normalized_match"},
        )
    if default_leaninteract_repo() is None:
        return BEqPlusResult(False, {}, "missing_leaninteract_repository")
    workspace = lean_workspace or default_lean_workspace()
    if workspace is None:
        return BEqPlusResult(False, {}, "missing_lean_mathlib_workspace")
    payload = json.dumps(
        {
            "reference": reference,
            "prediction": prediction,
            "timeout_sec": timeout_sec,
            "lean_workspace": str(workspace),
        }
    )
    proc = subprocess.Popen(
        [sys.executable, "-m", "vcg_benchmark.leaninteract_worker"],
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
        return BEqPlusResult(False, {}, f"timeout_after_{timeout_sec:g}_sec")
    if proc.returncode != 0:
        reason = (stderr or stdout or f"exit_code:{proc.returncode}").strip()
        return BEqPlusResult(False, {}, f"beq_plus_worker_error:{reason[-500:]}")
    try:
        result = json.loads(stdout)
    except json.JSONDecodeError:
        return BEqPlusResult(False, {}, "beq_plus_worker_malformed_json")
    if not isinstance(result, dict):
        return BEqPlusResult(False, {}, "beq_plus_worker_json_not_object")
    return BEqPlusResult(
        bool(result.get("available")),
        result.get("metrics") if isinstance(result.get("metrics"), dict) else {},
        str(result.get("reason", "")),
    )
