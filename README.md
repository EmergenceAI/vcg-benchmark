# VCG Benchmark

Minimal SpecGen benchmark harness.

This repository currently evaluates natural-language-to-formal specification
generation for Dafny and Lean using the preserved local SpecGen datasets.
Agents are black boxes invoked as subprocesses. Each agent receives one task JSON
on stdin and returns either raw formal-language text or JSON with an `output`
field.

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
