# VCG Benchmark

Minimal SpecGen benchmark harness.

This repository currently evaluates natural-language-to-formal specification
generation for Dafny and Lean using the preserved local SpecGen datasets.
Agents are black boxes invoked as subprocesses. Each agent receives one task JSON
on stdin and returns either raw formal-language text or JSON with an `output`
field.

## How To Read This Repo

Start with the benchmark flow before diving into individual metrics:

1. `src/vcg_benchmark/cli.py` defines the `vcg-bench` commands.
2. `src/vcg_benchmark/reports.py` runs tasks, calls agents, computes metrics,
   and writes `results.jsonl`, `summary.json`, and `summary.md`.
3. `src/vcg_benchmark/datasets.py` loads bundled CSV rows and
   `src/vcg_benchmark/tasks.py` normalizes them into `SpecGenTask` objects.
4. `src/vcg_benchmark/agents.py` is the black-box subprocess boundary. Agents
   only need to read one JSON task from stdin and print raw text or JSON.
5. `src/vcg_benchmark/metrics.py` dispatches to backend-specific metrics:
   `dafny_metrics.py` for Dafny and `lean_metrics.py` for Lean.
6. `src/vcg_benchmark/dafny.py` and `src/vcg_benchmark/lean.py` handle tool
   invocation, diagnostics, and lightweight source extraction.
7. `src/vcg_benchmark/*_adapter.py` files are optional bridges to external
   metric implementations. Missing tools return structured "unavailable"
   results instead of failing the whole benchmark.
8. `src/vcg_benchmark/dashboard.py` turns one or more result files into a
   static HTML dashboard.

The code intentionally keeps the benchmark harness small: language tools and
paper metric implementations are treated as optional infrastructure, while the
core JSONL result schema stays usable even when those tools are absent.

## Preflight

Use the local virtual environment and verify the relevant language tools before
running benchmark jobs:

```bash
/opt/homebrew/bin/python3.13 -m venv .venv
.venv/bin/python -m pip install -e .
dafny --version
lean --version
```

## Commands

```bash
.venv/bin/vcg-bench list-metrics
.venv/bin/vcg-bench list-metrics --backend lean
.venv/bin/vcg-bench audit-dataset --max-cases 5 --out-dir .eval-runs/audit
.venv/bin/vcg-bench audit-dataset --backend lean --max-cases 5 --out-dir .eval-runs/lean-audit
.venv/bin/vcg-bench run --max-cases 5 --out-dir .eval-runs/dev --agent python path/to/agent.py
.venv/bin/vcg-bench run --backend lean --max-cases 5 --out-dir .eval-runs/lean-dev --agent python path/to/agent.py
```

The `run` command passes one task at a time to the agent over stdin. Result files
are written as `results.jsonl`, `summary.json`, and `summary.md`.

Lean checking uses the reusable global Mathlib workspace at
`~/lean-workspaces/mathlib-global` when it exists, via `lake env lean --json`.
If that workspace is absent, the benchmark falls back to bare `lean --json`.
Override the workspace explicitly with `--lean-workspace`.

## Claude Vertex Baseline

The simple one-pass Claude baseline lives at `scripts/claude_vertex_agent.py`.
It uses Vertex AI via local `gcloud auth print-access-token`, sends only the
natural-language task to Claude, and returns the model's Dafny source. It does
not retry, format, lint, or run Dafny before returning.

```bash
.venv/bin/vcg-bench run \
  --max-cases 3 \
  --out-dir .eval-runs/claude-vertex-simple-3 \
  --agent-name claude-vertex-simple \
  --agent-version one-pass-prompt-v2 \
  --agent .venv/bin/python scripts/claude_vertex_agent.py
```

Configuration defaults come from `ANTHROPIC_VERTEX_PROJECT_ID`,
`ANTHROPIC_VERTEX_REGION`, and `ANTHROPIC_DEFAULT_SONNET_MODEL`, with fallback
defaults for this local setup.

The Lean one-pass Claude baseline lives at `scripts/claude_vertex_lean_agent.py`.
It uses the same Vertex setup, sends only the Lean SpecGen task input to Claude,
and returns Lean source without retries, linting, formatting, or Lean checking.

```bash
.venv/bin/vcg-bench run \
  --backend lean \
  --max-cases 3 \
  --out-dir .eval-runs/claude-vertex-lean-simple-3 \
  --agent-name claude-vertex-lean-simple \
  --agent-version one-pass-prompt-v1 \
  --agent .venv/bin/python scripts/claude_vertex_lean_agent.py
```

## LeanAide Baseline

The LeanAide adapter in `scripts/leanaide_agent.py` connects the benchmark's
black-box agent protocol to a running LeanAide HTTP server. Install and start
LeanAide from its own checkout (it pins its own Lean/Mathlib toolchain), then
run the Lean benchmark with:

```bash
.venv/bin/vcg-bench run \
  --backend lean \
  --max-cases 10 \
  --out-dir .eval-runs/leanaide-lean-10 \
  --agent-name leanaide \
  --agent-version upstream \
  --agent .venv/bin/python scripts/leanaide_agent.py
```

The adapter defaults to `http://127.0.0.1:7654` and LeanAide's `translate_def`
API so the complete behavioral specification body is preserved. Set
`LEANAIDE_URL` for another server. Advanced experiments may set
`LEANAIDE_API_TASK` to `translate_thm` or `translate_thm_detailed`.

For the Claude-on-Vertex study configuration, start the local bridge in a
separate terminal:

```bash
.venv/bin/python scripts/leanaide_vertex_server.py \
  --leanaide-repo .external-tools/LeanAide
```

The bridge disables retrieval examples, requests one deterministic response,
and exposes the HTTP endpoint consumed by `scripts/leanaide_agent.py`.
