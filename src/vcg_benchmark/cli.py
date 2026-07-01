"""Command-line interface for the Dafny SpecGen benchmark."""

from __future__ import annotations

import argparse
from pathlib import Path

from .agents import AgentOutput, SubprocessAgent
from .datasets import load_tasks
from .metrics import compute_metrics, metric_names
from .reports import BenchmarkResult, run_benchmark, write_reports


def _common_dataset_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--backend", choices=["dafny", "lean"], default="dafny")
    parser.add_argument(
        "--lean-workspace",
        type=Path,
        default=None,
        help="Lake workspace used for Lean checks; defaults to ~/lean-workspaces/mathlib-global when present.",
    )
    parser.add_argument("--dataset-root", type=Path, default=None)
    parser.add_argument("--max-cases", type=int, default=None)
    parser.add_argument("--source-dataset", action="append", default=None)
    parser.add_argument("--timeout-sec", type=float, default=30.0)
    parser.add_argument("--out-dir", type=Path, required=True)


def _source_filter(values: list[str] | None) -> set[str] | None:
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
        max_cases=args.max_cases,
        source_datasets=_source_filter(args.source_dataset),
        timeout_sec=args.timeout_sec,
        lean_workspace=args.lean_workspace,
    )
    print(f"Ran {len(report.results)} task(s); output={report.run_dir}")


def cmd_audit_dataset(args: argparse.Namespace) -> None:
    """Audit ground-truth artifacts using the same metric path."""
    results: list[BenchmarkResult] = []
    tasks = load_tasks(
        args.dataset_root,
        backend=args.backend,
        max_cases=args.max_cases,
        source_datasets=_source_filter(args.source_dataset),
    )
    for task in tasks:
        output = AgentOutput(output=task.reference, raw_output=task.reference)
        metrics = compute_metrics(
            task,
            output,
            timeout_sec=args.timeout_sec,
            lean_workspace=args.lean_workspace,
        )
        results.append(
            BenchmarkResult(
                task_id=task.task_id,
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
    for name in metric_names(args.backend):
        print(name)
    extra_by_backend = {
        "dafny": [
            "diagnostic_parse_count",
            "diagnostic_type_count",
            "diagnostic_resolution_count",
            "diagnostic_precondition_count",
            "diagnostic_postcondition_count",
            "diagnostic_assertion_count",
            "diagnostic_termination_count",
            "diagnostic_other_verification_count",
            "diagnostic_warning_count",
            "hole_assume_count",
            "hole_axiom_attribute_count",
            "hole_verify_false_count",
            "hole_bodyless_declaration_count",
            "hole_contract_level_escape_count",
        ],
        "lean": [
            "diagnostic_parse_count",
            "diagnostic_elaboration_count",
            "diagnostic_type_count",
            "diagnostic_import_count",
            "diagnostic_termination_count",
            "diagnostic_other_count",
            "diagnostic_warning_count",
        ],
    }
    for name in extra_by_backend[args.backend]:
        print(name)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser."""
    parser = argparse.ArgumentParser(prog="vcg-bench")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run SpecGen against an agent")
    _common_dataset_args(run)
    run.add_argument("--agent-name", default="subprocess-agent")
    run.add_argument("--agent-version", default="dev")
    run.add_argument("--agent-timeout-sec", type=float, default=600.0)
    run.add_argument("--agent", nargs=argparse.REMAINDER, required=True)
    run.set_defaults(func=cmd_run)

    audit = sub.add_parser("audit-dataset", help="audit the ground-truth dataset")
    _common_dataset_args(audit)
    audit.set_defaults(func=cmd_audit_dataset)

    metrics = sub.add_parser("list-metrics", help="list emitted metric names")
    metrics.add_argument("--backend", choices=["dafny", "lean"], default="dafny")
    metrics.set_defaults(func=cmd_list_metrics)
    return parser


def main() -> None:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
