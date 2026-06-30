# VCG Benchmark

Minimal Dafny SpecGen benchmark harness.

This repository currently evaluates only natural-language-to-Dafny specification
generation using the preserved dataset at `datasets/specgen_dafny/train.csv`.
Agents are black boxes invoked as subprocesses. Each agent receives one task JSON
on stdin and returns either raw Dafny text or JSON with an `output` field.

## Preflight

Use the local virtual environment and verify Dafny before running benchmark jobs:

```bash
/opt/homebrew/bin/python3.13 -m venv .venv
.venv/bin/python -m pip install -e .
dafny --version
```

## Commands

```bash
.venv/bin/vcg-bench list-metrics
.venv/bin/vcg-bench audit-dataset --max-cases 5 --out-dir .eval-runs/audit
.venv/bin/vcg-bench run --max-cases 5 --out-dir .eval-runs/dev --agent python path/to/agent.py
```

The `run` command passes one task at a time to the agent over stdin. Result files
are written as `results.jsonl`, `summary.json`, and `summary.md`.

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
