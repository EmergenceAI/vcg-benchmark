#!/usr/bin/env python3
"""Run resumable Lean SpecGen experiments with fixed per-phase worker pools."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

SOURCES = {"verina": "sunblaze-ucb/verina", "clever": "amitayusht/clever"}
AGENTS = {
    "leanflow": "leanflow_specgen_agent.py",
    "leanaide": "leanaide_agent.py",
    "verina": "verina_vertex_specgen_agent.py",
    "clever": "clever_vertex_specgen_agent.py",
    "prompted_baseline": "claude_vertex_lean_agent.py",
}


def csv_names(value: str) -> list[str]:
    names = list(dict.fromkeys(part.strip().lower() for part in value.split(",")))
    if not names or any(not name for name in names):
        raise argparse.ArgumentTypeError("provide a nonempty comma-separated list")
    return names


def positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agents", type=csv_names, default="baseline,clever,verina")
    parser.add_argument("--sources", type=csv_names, default="verina,clever")
    parser.add_argument("--metrics", type=csv_names, default="typecheck,fast,verina,beq,gted",
                        help="default/all: typecheck,fast,verina,beq,gted; LeanScorer is not needed for this experiment")
    limits = parser.add_mutually_exclusive_group()
    limits.add_argument("--sample-cases", type=positive, default=None,
                        help="sample rows per source; default: all rows")
    limits.add_argument("--all-cases", action="store_true")
    parser.add_argument("--seed", type=int, default=20260723)
    parser.add_argument("--out-dir", type=Path,
                        default=ROOT / ".eval-runs" / datetime.now().strftime("experiments-%Y%m%d-%H%M%S"))
    parser.add_argument("--dataset-root", type=Path)
    parser.add_argument("--lean-workspace", type=Path)
    for name, count in (("generation", 6), ("validation", 4), ("typecheck", 4),
                        ("beq", 2), ("gted", 2)):
        parser.add_argument(f"--{name}-workers", type=positive, default=count)
    parser.add_argument("--gted-batch-size", type=positive, default=2)
    parser.add_argument("--timeout-sec", type=positive, default=3600)
    parser.add_argument("--phase", choices=("all", "generation", "metrics"), default="all")
    parser.add_argument("--dry-run", action="store_true", help="validate selection and print plan without API calls")
    parser.add_argument("--start-leanaide", action="store_true",
                        help="start/reuse the persistent local LeanAide server")
    parser.add_argument("--no-progress", action="store_true")
    parser.add_argument("--allow-permanent-generation-failures", action="store_true",
                        help="continue past rejected/empty candidates; failed rows remain retryable on resume")
    return parser


def plan_pairs(agents: list[str], sources: list[str]):
    pairs, skipped = [], []
    for source in sources:
        for agent in agents:
            if agent == "verina" and source != "verina":
                skipped.append({"agent": agent, "source": source,
                                "reason": "VERINA upstream requires native VERINA inputs"})
                continue
            script = AGENTS[agent]
            if agent == "clever" and source == "verina":
                script = "clever_vertex_verina_specgen_agent.py"
            pairs.append({"agent": agent, "source": source, "script": script})
    return pairs, skipped


def merge_plan(previous: dict, requested: dict) -> dict:
    """Extend an experiment without changing the rows of an existing source."""
    for source, rows in requested["sample_task_ids"].items():
        old_rows = previous.get("sample_task_ids", {}).get(source)
        if old_rows is not None and old_rows != rows:
            raise ValueError(f"different rows for {source}; use the original sample/seed options")
    old_metrics = previous.get("metrics")
    if old_metrics is None and previous.get("leanscorer") == "disabled":
        old_metrics = ["typecheck", "fast", "verina", "beq", "gted"]
    if set(old_metrics or []) != set(requested["metrics"]):
        raise ValueError("different metrics; use the original --metrics selection")
    result = {**previous, **requested}
    result["sample_task_ids"] = {**previous.get("sample_task_ids", {}), **requested["sample_task_ids"]}
    for key in ("pairs", "skipped"):
        entries = {(p["source"], p["agent"]): p for p in previous.get(key, [])}
        entries.update({(p["source"], p["agent"]): p for p in requested[key]})
        result[key] = list(entries.values())
    return result


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.agents = list(dict.fromkeys("prompted_baseline" if a == "baseline" else a for a in args.agents))
    metric_names = {"typecheck", "fast", "verina", "beq", "gted"}
    if args.metrics == ["all"]:
        selected_metrics = metric_names
    else:
        selected_metrics = set(args.metrics)
        if selected_metrics - metric_names:
            parser.error("unknown metrics; choose all or " + ",".join(sorted(metric_names)))
    for label, selected, allowed in (("agents", args.agents, AGENTS), ("sources", args.sources, SOURCES)):
        unknown = set(selected) - set(allowed)
        if unknown:
            parser.error(f"unknown {label}: {', '.join(sorted(unknown))}; choose {', '.join(allowed)}")
    from vcg_benchmark.datasets import load_tasks
    from vcg_benchmark.runtime import configure_local_runtime
    configure_local_runtime(ROOT)
    pairs, skipped = plan_pairs(args.agents, args.sources)
    if not pairs:
        parser.error("selection has no supported agent/source pairs")
    samples = {}
    for source in args.sources:
        tasks = load_tasks(args.dataset_root, backend="lean", stage="specgen",
                           source_datasets={SOURCES[source]}, random_seed=args.seed,
                           sample_cases=None if args.all_cases else args.sample_cases)
        if not tasks:
            parser.error(f"no tasks for {source}")
        samples[source] = [task.task_id for task in tasks]
    plan = {"pairs": pairs, "skipped": skipped, "sample_task_ids": samples,
            "seed": args.seed, "metrics": sorted(selected_metrics),
            "excluded_metrics": {"leanscorer": "not_needed_for_this_experiment"},
            "workers": {name: getattr(args, f"{name}_workers") for name in
                        ("generation", "validation", "typecheck", "beq", "gted")}}
    manifest = args.out_dir.resolve() / "experiment-plan.json"
    if manifest.exists():
        try:
            plan = merge_plan(json.loads(manifest.read_text()), plan)
        except ValueError as exc:
            parser.error(str(exc))
    print(json.dumps({**plan, "requested_pairs": pairs}, indent=2), flush=True)
    if args.dry_run:
        return 0
    args.out_dir = args.out_dir.resolve()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    manifest = args.out_dir / "experiment-plan.json"
    temporary = manifest.with_suffix(".tmp")
    temporary.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    temporary.replace(manifest)
    if "leanaide" in args.agents and args.phase != "metrics":
        if args.start_leanaide:
            subprocess.run([sys.executable, str(ROOT / "scripts/leanaide_server_ctl.py"), "start"],
                           cwd=ROOT, check=True)
        from urllib.request import urlopen
        try:
            with urlopen(os.environ.get("LEANAIDE_URL", "http://127.0.0.1:7654"), timeout=5) as response:
                if response.status != 200:
                    raise RuntimeError("endpoint is not ready")
        except Exception as exc:
            parser.error(f"LeanAide is unavailable: {exc}; use --start-leanaide or set LEANAIDE_URL")
    from vcg_benchmark.agents import SubprocessAgent
    from vcg_benchmark.reports import run_benchmark
    from vcg_benchmark.dashboard import write_dashboard
    outputs = []
    phases = ("generation", "metrics") if args.phase == "all" else (args.phase,)
    for phase in phases:
        for pair in pairs:
            agent, source = pair["agent"], pair["source"]
            destination = args.out_dir / source / agent
            print(f"{phase}: {agent} / {source} -> {destination}", flush=True)
            run_benchmark(
                agent=SubprocessAgent([sys.executable, str(ROOT / "scripts" / pair["script"])],
                                      name=agent, version="experiment-v1", timeout_sec=args.timeout_sec),
                out_dir=destination, dataset_root=args.dataset_root, backend="lean", stage="specgen",
                sample_cases=None if args.all_cases else args.sample_cases, random_seed=args.seed,
                source_datasets={SOURCES[source]}, timeout_sec=args.timeout_sec,
                lean_workspace=args.lean_workspace,
                metric_groups=selected_metrics,
                disable_leanscorer="leanscorer" not in selected_metrics, abort_on_auth_error=True,
                generation_workers=args.generation_workers, validation_workers=args.validation_workers,
                typecheck_workers=args.typecheck_workers, beq_workers=args.beq_workers,
                gted_workers=args.gted_workers, gted_batch_size=args.gted_batch_size,
                generation_only=phase == "generation", metrics_only=phase == "metrics",
                allow_permanent_generation_failures=args.allow_permanent_generation_failures,
                show_progress=not args.no_progress,
            )
            if phase == "metrics":
                outputs.append(destination)
    if outputs:
        # Include previously evaluated agents even when only a new agent ran.
        outputs = list(dict.fromkeys(outputs + [
            args.out_dir / p["source"] / p["agent"] for p in plan["pairs"]
            if (args.out_dir / p["source"] / p["agent"] / "results.jsonl").is_file()
        ]))
        dashboard = write_dashboard(result_paths=outputs, out_dir=args.out_dir / "dashboard",
                                    title="Lean SpecGen experiments")
        print(f"Dashboard: {dashboard}")
    print(f"Results: {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
