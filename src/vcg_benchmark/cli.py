"""Command-line interface for the SpecGen benchmark.

This module is intentionally thin: parse user options, build the right agent or
audit mode, and then hand the actual work to `reports.py` and `metrics.py`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import textwrap

from .agents import AgentOutput, SubprocessAgent
from .dashboard import write_dashboard
from .datasets import load_tasks
from .lean_session import with_lean_sessions
from .metrics import compute_metrics, metric_catalog, metric_names
from .reports import BenchmarkResult, run_benchmark, write_reports
from .metrics.lean.profiles import (
    DEFAULT_LEAN_SPECGEN_PROFILE,
    LEAN_SPECGEN_COMMON_PROFILE,
    LEAN_SPECGEN_FULL_PROFILE,
)


def _common_dataset_args(parser: argparse.ArgumentParser) -> None:
    """Attach options shared by real runs and dataset audits."""
    parser.add_argument("--backend", choices=["dafny", "lean"], default="dafny")
    parser.add_argument("--stage", choices=["specgen", "proofgen"], default="specgen")
    parser.add_argument(
        "--lean-workspace",
        type=Path,
        default=None,
        help="Lake workspace used for Lean checks; defaults to ~/lean-workspaces/mathlib-global when present.",
    )
    parser.add_argument("--dataset-root", type=Path, default=None)
    case_limit = parser.add_mutually_exclusive_group()
    case_limit.add_argument("--max-cases", type=int, default=None)
    case_limit.add_argument(
        "--sample-cases",
        type=int,
        default=None,
        help="select this many matching tasks uniformly without replacement",
    )
    parser.add_argument(
        "--random-seed",
        type=int,
        default=0,
        help="seed used by --sample-cases; reuse it to compare agents on identical rows",
    )
    parser.add_argument(
        "--no-progress",
        action="store_true",
        help="disable nested example/metric tqdm progress bars",
    )
    parser.add_argument("--source-dataset", action="append", default=None)
    parser.add_argument("--timeout-sec", type=float, default=30.0)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--lean-beq-command", default=None)
    parser.add_argument("--lean-gted-command", default=None)
    parser.add_argument("--lean-leanscorer-command", default=None)


def _source_filter(values: list[str] | None) -> set[str] | None:
    """Convert repeated `--source-dataset` values into a set filter."""
    return set(values) if values else None


def cmd_run(args: argparse.Namespace) -> None:
    """Run benchmark tasks against a subprocess agent."""
    if not args.agent:
        raise SystemExit("--agent requires a command")
    agent = SubprocessAgent(
        command=args.agent,
        name=args.agent_name,
        version=args.agent_version,
        timeout_sec=args.agent_timeout_sec,
    )
    report = run_benchmark(
        agent=agent,
        out_dir=args.out_dir,
        dataset_root=args.dataset_root,
        backend=args.backend,
        stage=args.stage,
        max_cases=args.max_cases,
        sample_cases=args.sample_cases,
        random_seed=args.random_seed,
        source_datasets=_source_filter(args.source_dataset),
        timeout_sec=args.timeout_sec,
        lean_workspace=args.lean_workspace,
        lean_beq_command=args.lean_beq_command,
        lean_gted_command=args.lean_gted_command,
        lean_leanscorer_command=args.lean_leanscorer_command,
        disable_beq=args.disable_beq,
        disable_gted=args.disable_gted,
        disable_leanscorer=args.disable_leanscorer,
        abort_on_auth_error=args.abort_on_auth_error,
        legacy_sequential=args.legacy_sequential,
        generation_workers=args.generation_workers,
        validation_workers=args.validation_workers,
        typecheck_workers=args.typecheck_workers,
        beq_workers=args.beq_workers,
        gted_workers=args.gted_workers,
        gted_batch_size=args.gted_batch_size,
        show_progress=not args.no_progress,
        metric_profile=(
            LEAN_SPECGEN_COMMON_PROFILE
            if args.common_metrics_only
            else args.metric_profile
        ),
        generation_only=args.generation_only,
        metrics_only=args.metrics_only,
        allow_permanent_generation_failures=args.allow_permanent_generation_failures,
        refresh_generation_cache=args.refresh_generation_cache,
    )
    if args.generation_only:
        summary = report.summary
        print(
            "Generation-only run: "
            f"successful={summary.get('successful', 0)}/"
            f"{summary.get('expected_row_count', 0)}, "
            f"permanent_failures={summary.get('permanent_failures', 0)}; "
            f"output={report.run_dir}"
        )
    else:
        print(f"Ran {len(report.results)} task(s); output={report.run_dir}")


@with_lean_sessions
def cmd_audit_dataset(args: argparse.Namespace) -> None:
    """Audit ground-truth artifacts using the same metric path.

    This is a useful preflight: if references fail here, the problem is likely
    dataset/tool configuration rather than an evaluated agent.
    """
    results: list[BenchmarkResult] = []
    tasks = load_tasks(
        args.dataset_root,
        backend=args.backend,
        stage=args.stage,
        max_cases=args.max_cases,
        sample_cases=args.sample_cases,
        random_seed=args.random_seed,
        source_datasets=_source_filter(args.source_dataset),
    )
    for task in tasks:
        output = AgentOutput(output=task.reference, raw_output=task.reference)
        metrics = compute_metrics(
            task,
            output,
            timeout_sec=args.timeout_sec,
            lean_workspace=args.lean_workspace,
            lean_beq_command=args.lean_beq_command,
            lean_gted_command=args.lean_gted_command,
            lean_leanscorer_command=args.lean_leanscorer_command,
        )
        results.append(
            BenchmarkResult(
                task_id=task.task_id,
                stage=task.stage,
                backend=task.backend,
                language=task.language,
                source_dataset=task.source_dataset,
                source_split=task.source_split,
                source_id=task.source_id,
                task_family_id=task.task_family_id,
                prediction=task.reference,
                reference=task.reference,
                metrics=metrics,
                agent={"name": "dataset-audit", "version": "ground-truth"},
                latency_sec=0.0,
            )
        )
    report = write_reports(results, args.out_dir)
    print(f"Audited {len(report.results)} task(s); output={report.run_dir}")


def cmd_list_metrics(args: argparse.Namespace) -> None:
    """Print the metric names emitted by the harness."""
    if args.details:
        # The detailed table is generated from the same catalog shipped in
        # summaries, so CLI docs and machine-readable metadata stay in sync.
        by_category: dict[str, list[object]] = {}
        for definition in metric_catalog(args.backend, args.stage):
            by_category.setdefault(definition.category, []).append(definition)
        stage_title = "SpecGen" if args.stage == "specgen" else "ProofGen"
        print(f"{stage_title} metrics ({args.backend})")
        print("=" * (18 + len(args.backend)))
        for category, definitions in by_category.items():
            name_width = min(max(len(definition.name) for definition in definitions), 38)
            type_width = max(len("Type"), *(len(definition.metric_type) for definition in definitions))
            availability_width = max(
                len("Availability"), *(len(definition.availability) for definition in definitions)
            )
            description_width = max(42, 100 - name_width - type_width - availability_width - 9)
            print()
            print(category.title())
            print("-" * len(category))
            print(
                f"{'Metric':<{name_width}}  {'Type':<{type_width}}  "
                f"{'Availability':<{availability_width}}  Description"
            )
            print(
                f"{'-' * name_width}  {'-' * type_width}  "
                f"{'-' * availability_width}  {'-' * description_width}"
            )
            for definition in definitions:
                wrapped = textwrap.wrap(definition.description, width=description_width) or [""]
                metric_name = definition.name
                for index, line in enumerate(wrapped):
                    name = metric_name if index == 0 else ""
                    metric_type = definition.metric_type if index == 0 else ""
                    availability = definition.availability if index == 0 else ""
                    if len(name) > name_width:
                        name = name[: name_width - 1] + "…"
                    print(
                        f"{name:<{name_width}}  {metric_type:<{type_width}}  "
                        f"{availability:<{availability_width}}  {line}"
                    )
        return
    for name in metric_names(args.backend, args.stage):
        print(name)


def cmd_dashboard(args: argparse.Namespace) -> None:
    """Generate a static dashboard for benchmark result files."""
    html_path = write_dashboard(
        result_paths=args.results,
        out_dir=args.out_dir,
        title=args.title,
    )
    print(f"Wrote dashboard: {html_path}")


def cmd_inspect_generation_cache(args: argparse.Namespace) -> None:
    """Report cache status without invoking an agent or changing the store."""
    manifest_path = args.run_dir / "generation-manifest.json"
    generations_path = args.run_dir / "generations.jsonl"
    attempts_path = args.run_dir / "generation-attempts.jsonl"
    expected_ids: set[str] = set()
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        expected_ids = set(manifest.get("dataset", {}).get("task_ids", []))
    successful: set[str] = set()
    if generations_path.is_file():
        for line in generations_path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("status") == "success":
                successful.add(str(row.get("task_id", "")))
    final_attempts: dict[str, str] = {}
    if attempts_path.is_file():
        for line in attempts_path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            final_attempts[str(row.get("task_id", ""))] = str(row.get("status", ""))
    payload = {
        "expected": len(expected_ids),
        "successful": len(successful),
        "retryable": sum(status in {"retryable", "truncated"} for status in final_attempts.values()),
        "permanent_failure": sum(status == "permanent_failure" for status in final_attempts.values()),
        "authentication_failure": sum(status == "authentication_failure" for status in final_attempts.values()),
        "missing": len(expected_ids - successful) if expected_ids else None,
    }
    print(json.dumps(payload, indent=2, sort_keys=True))


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser."""
    parser = argparse.ArgumentParser(prog="vcg-bench")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run SpecGen against an agent")
    _common_dataset_args(run)
    run.add_argument("--agent-name", default="subprocess-agent")
    run.add_argument("--agent-version", default="dev")
    run.add_argument("--agent-timeout-sec", type=float, default=600.0)
    run.add_argument(
        "--disable-beq",
        action="store_true",
        help="record BEq+ as unavailable without starting LeanInteract",
    )
    run.add_argument(
        "--disable-gted",
        action="store_true",
        help="record GTED as unavailable without starting its worker",
    )
    run.add_argument(
        "--disable-leanscorer",
        action="store_true",
        help="record LeanScorer as unavailable without invoking its LLM-backed adapter",
    )
    run.add_argument(
        "--abort-on-auth-error",
        action="store_true",
        help="abort immediately when agent generation reports an authentication failure",
    )
    run.add_argument(
        "--allow-permanent-generation-failures",
        action="store_true",
        help="explicitly continue metrics/reporting with cached permanent agent failures",
    )
    run.add_argument(
        "--refresh",
        dest="refresh_generation_cache",
        action="store_true",
        help="discard cached generations/checkpoints in --out-dir and regenerate",
    )
    run.add_argument(
        "--common-metrics-only",
        action="store_true",
        help=argparse.SUPPRESS,
    )
    run.add_argument(
        "--metric-profile",
        choices=[LEAN_SPECGEN_COMMON_PROFILE, LEAN_SPECGEN_FULL_PROFILE],
        default=DEFAULT_LEAN_SPECGEN_PROFILE,
        help="named Lean SpecGen metric profile",
    )
    stages = run.add_mutually_exclusive_group()
    stages.add_argument(
        "--generation-only",
        action="store_true",
        help="cache agent outputs and stop before metric evaluation",
    )
    stages.add_argument(
        "--metrics-only",
        action="store_true",
        help="require cached outputs and run metrics without invoking the agent",
    )
    run.add_argument(
        "--legacy-sequential",
        action="store_true",
        help="use the original row-by-row Lean SpecGen metric engine",
    )
    run.add_argument("--generation-workers", type=int, default=1,
                     help="maximum concurrent generation calls for Lean SpecGen")
    run.add_argument("--validation-workers", type=int, default=4,
                     help="fixed worker pool for local validation metrics")
    run.add_argument(
        "--typecheck-workers",
        type=int,
        default=1,
        help="persistent Lean workers (each retains its own Mathlib environment)",
    )
    run.add_argument(
        "--beq-workers",
        type=int,
        default=1,
        help="persistent LeanInteract servers for batched BEq+",
    )
    run.add_argument(
        "--gted-workers",
        type=int,
        default=1,
        help="parallel persistent GTED batch workers for Lean SpecGen",
    )
    run.add_argument(
        "--gted-batch-size",
        type=int,
        default=32,
        help="pairs sent to each persistent GTED batch request",
    )
    run.add_argument("--agent", nargs=argparse.REMAINDER, required=True)
    run.set_defaults(func=cmd_run)

    audit = sub.add_parser("audit-dataset", help="audit the ground-truth dataset")
    _common_dataset_args(audit)
    audit.set_defaults(func=cmd_audit_dataset)

    metrics = sub.add_parser("list-metrics", help="list emitted metric names")
    metrics.add_argument("--backend", choices=["dafny", "lean"], default="dafny")
    metrics.add_argument("--stage", choices=["specgen", "proofgen"], default="specgen")
    metrics.add_argument("--details", action="store_true")
    metrics.set_defaults(func=cmd_list_metrics)

    dashboard = sub.add_parser("dashboard", help="generate a static metrics dashboard")
    dashboard.add_argument("--results", type=Path, nargs="+", required=True)
    dashboard.add_argument("--out-dir", type=Path, required=True)
    dashboard.add_argument("--title", default="SpecGen Metrics Dashboard")
    dashboard.set_defaults(func=cmd_dashboard)

    inspect_cache = sub.add_parser(
        "inspect-generation-cache", help="inspect a durable generation cache"
    )
    inspect_cache.add_argument("--run-dir", type=Path, required=True)
    inspect_cache.set_defaults(func=cmd_inspect_generation_cache)
    return parser


def main() -> None:
    """CLI entry point."""
    from .runtime import configure_local_runtime
    configure_local_runtime()
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
