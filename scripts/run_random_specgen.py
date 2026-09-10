"""Reproducible OpenAI comparison on five VERINA and five CLEVER rows."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / ".eval-runs/random10-openai-20260909")
    parser.add_argument("--seed", type=int, default=20260909)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--generation-only", action="store_true")
    mode.add_argument("--metrics-only", action="store_true")
    parser.add_argument("--generation-source", type=Path, help="Read-only original run for provenance-preserving metrics replay")
    args = parser.parse_args()
    if args.generation_source and (not args.metrics_only or args.generation_source.resolve() == args.out.resolve()):
        parser.error("--generation-source requires --metrics-only and a separate --out")

    os.chdir(ROOT)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    os.environ["PYTHONUTF8"] = "1"
    from vcg_benchmark.runtime import configure_local_runtime
    configure_local_runtime(ROOT)
    os.environ["VCG_LLM_PROVIDER"] = "openai"
    os.environ["OPENAI_BASE_URL"] = "https://api.openai.com/v1"
    os.environ["OPENAI_MODEL"] = "gpt-5.6"
    os.environ["OPENAI_REASONING_EFFORT"] = "medium"
    os.environ["OPENAI_MAX_OUTPUT_TOKENS"] = "4096"
    os.environ["OPENAI_MAX_OUTPUT_TOKENS_CEILING"] = "16384"
    os.environ["VCG_LEAN_TYPECHECK_TIMEOUT_SEC"] = "60"
    os.environ["VCG_LEAN_BEQ_TIMEOUT_SEC"] = "180"
    os.environ["VCG_LEAN_GTED_TIMEOUT_SEC"] = "300"
    os.environ["VCG_GTED_NUM_SERVERS"] = "1"
    from llm_provider import openai_api_key, call_openai_messages
    key = openai_api_key()
    assert key == os.environ["OPENAI_API_KEY"].strip()
    os.environ["VCG_LEANSCORER_PROVIDER"] = "openai_responses"
    os.environ["VCG_LEANSCORER_API_KEY"] = key
    os.environ["VCG_LEANSCORER_BASE_URL"] = os.environ["OPENAI_BASE_URL"]
    os.environ["VCG_LEANSCORER_MODEL"] = os.environ["OPENAI_MODEL"]
    del key
    from vcg_benchmark.agents import SubprocessAgent
    from vcg_benchmark.datasets import load_tasks
    from vcg_benchmark.lean_session import LeanSession
    from vcg_benchmark.reports import run_benchmark
    from vcg_benchmark.dashboard import write_dashboard
    from vcg_benchmark.metrics import metric_names
    workspace = ROOT / ".external-tools/mathlib-v4.20.0"
    os.environ["VCG_GTED_LEAN_WORKSPACE"] = str(workspace)
    os.environ["VCG_LAKE_SERVE_WRAPPER"] = str(ROOT / ".runtime/gted-lake-serve")
    sources = {"verina": "sunblaze-ucb/verina", "clever": "amitayusht/clever"}
    jobs = [
        ("prompted-verina", "prompted-model", "claude_vertex_lean_agent.py", "verina"),
        ("prompted-clever", "prompted-model", "claude_vertex_lean_agent.py", "clever"),
        ("clever-verina", "clever-upstream", "clever_vertex_verina_specgen_agent.py", "verina"),
        ("clever-clever", "clever-upstream", "clever_vertex_specgen_agent.py", "clever"),
        ("verina-verina", "verina-upstream", "verina_vertex_specgen_agent.py", "verina"),
    ]
    manifest = {
        "seed": args.seed, "rows_per_source": 5, "unique_rows": 10,
        "planned_agent_row_evaluations": 25,
        "provider": "openai", "api": "responses", "model": "gpt-5.6",
        "reasoning_effort": "medium", "credential_source": "OPENAI_API_KEY",
        "credential_present_and_helper_verified": True,
        "lean_workspace": str(workspace), "persistent_lean_sessions": True,
        "lean_document_mode": "project_file_no_dependency_rebuild",
        "sample": {name: [t.task_id for t in load_tasks(backend="lean", stage="specgen", source_datasets={source}, sample_cases=5, random_seed=args.seed)] for name, source in sources.items()},
        "jobs": jobs,
        "unavailable_agents": {"leanaide": "Separate Lean 4.22 toolchain and LeanAide .lake build are absent; prepared evaluator is Lean 4.20."},
        "inapplicable": {"verina-upstream_on_clever": "Upstream VERINA wrapper accepts VERINA tasks only."},
    }
    def save(name, value):
        (out / name).write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    def status(phase, **extra):
        value = {"phase": phase, "time": datetime.now(timezone.utc).isoformat(), **extra}
        save("status.json", value)
        print(json.dumps(value), flush=True)
    if args.generation_source:
        source_manifest = json.loads((args.generation_source / "manifest.json").read_text())
        if manifest["sample"] != source_manifest["sample"]:
            raise ValueError("Migrated sample differs from original")
        manifest["generation_provenance"] = {"source_run": str(args.generation_source.resolve()), "source_manifest": source_manifest}
        import shutil
        if not (out / "openai-preflight.json").exists():
            shutil.copy2(args.generation_source / "openai-preflight.json", out / "openai-preflight.json")
    save("manifest.json", manifest)
    if not args.generation_only:
        status("warming_lean")
        with LeanSession(workspace, init_timeout_sec=600) as session:
            checks = []
            for n in (1, 2):
                result = session.check(f"import Mathlib\nexample : {n} + 1 = {n+1} := by norm_num\n", timeout_sec=60)
                checks.append({"ok": result.ok, "elapsed_sec": result.elapsed_sec, "version": result.version, "pid": session.pid, "starts": session.starts})
            save("lean-warm-check.json", checks)
            if not all(c["ok"] for c in checks) or session.starts != 1:
                raise RuntimeError("Warm Lean preflight failed")
    status("checking_openai")
    if not (out / "openai-preflight.json").exists():
        text, usage, raw = call_openai_messages([{"role": "user", "content": "Reply with exactly OK."}], max_tokens=256)
        save("openai-preflight.json", {"text": text, "usage": usage, "response": raw, "credential_source": "OPENAI_API_KEY"})
        if raw.get("status") != "completed" or not text:
            raise RuntimeError("OpenAI preflight did not complete")
    def publish():
        paths = [out / job[0] / "results.jsonl" for job in jobs if (out / job[0] / "results.jsonl").exists()]
        if not paths:
            return
        write_dashboard(result_paths=paths, out_dir=out / "dashboard", title="10-row VERINA/CLEVER OpenAI comparison")
        names = metric_names("lean")
        lines = ["# Random 10-row OpenAI comparison", "", "Unavailable metrics are shown as null; see each run's metric_details for reasons.", ""]
        for path in paths:
            for raw in path.read_text(encoding="utf-8").splitlines():
                row = json.loads(raw)
                lines += [f"## {path.parent.name}: {row.get('task_id', '')}", "", "| Metric | Value |", "| --- | --- |"]
                lines += [f"| {name} | {json.dumps(row.get('metrics', {}).get(name))} |" for name in names]
                lines.append("")
        (out / "metrics.md").write_text("\n".join(lines), encoding="utf-8")
    errors = []
    phases = ("generation",) if args.generation_only else ("metrics",) if args.metrics_only else ("generation", "metrics")
    for phase in phases:
        for job, agent_name, script, source in jobs:
            status(phase, job=job)
            os.environ["VCG_VERINA_TRACE_PATH"] = str(out / job / "api-calls.jsonl")
            try:
                report = run_benchmark(
                    agent=SubprocessAgent(command=[sys.executable, str(ROOT / "scripts" / script)], name=agent_name, version="random10-openai-v1", timeout_sec=1200),
                    out_dir=out / job, backend="lean", stage="specgen", source_datasets={sources[source]}, sample_cases=5, random_seed=args.seed,
                    lean_workspace=workspace, timeout_sec=60, typecheck_workers=1, beq_workers=1, gted_workers=1, gted_batch_size=1,
                    generation_only=phase == "generation", metrics_only=phase == "metrics", abort_on_auth_error=True,
                    generation_source=args.generation_source / job if args.generation_source else None,
                    allow_permanent_generation_failures=True, show_progress=True,
                )
            except Exception as exc:
                errors.append({"phase": phase, "job": job, "error": str(exc)})
                save("errors.json", errors)
                print(json.dumps(errors[-1]), flush=True)
                if "auth" in str(exc).lower() or "api_key" in str(exc).lower():
                    raise
            publish()
    status("generation_complete_metrics_pending" if args.generation_only else "complete_with_errors" if errors else "complete", errors=errors)
    publish()


if __name__ == "__main__":
    main()
