# VCG Benchmark

Minimal SpecGen benchmark harness.

This repository currently evaluates natural-language-to-formal specification
generation for Dafny and Lean using the preserved local SpecGen datasets.
Agents are black boxes invoked as subprocesses. Each agent receives one task JSON
on stdin and returns either raw formal-language text or JSON with an `output`
field.

Lean ProofGen is also supported. Its metrics and implementation provenance are
documented in [`PROOFGEN_METRICS.md`](PROOFGEN_METRICS.md).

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
.venv/bin/vcg-bench list-metrics --backend lean --stage proofgen --details
.venv/bin/vcg-bench audit-dataset --max-cases 5 --out-dir .eval-runs/audit
.venv/bin/vcg-bench audit-dataset --backend lean --max-cases 5 --out-dir .eval-runs/lean-audit
.venv/bin/vcg-bench run --max-cases 5 --out-dir .eval-runs/dev --agent python path/to/agent.py
.venv/bin/vcg-bench run --backend lean --max-cases 5 --out-dir .eval-runs/lean-dev --agent python path/to/agent.py
.venv/bin/vcg-bench run --backend lean --stage proofgen --max-cases 5 \
  --out-dir .eval-runs/lean-proofgen-dev --agent python path/to/proof-agent.py
```

ProofGen agents receive the theorem context in `input` and should return either
a proof completion (`by ...` or `:= by ...`) or a complete Lean source
artifact. Auxiliary lemma declarations followed by a column-zero final `by`
completion are inserted before the target theorem. VeriSoftBench tasks require
the original repository workspace passed via `--lean-workspace`; without it,
kernel-checked metrics are explicitly unavailable while static quality metrics
are still reported.

The `run` command passes one task at a time to the agent over stdin. Result files
are written as `results.jsonl`, `summary.json`, and `summary.md`.

Lean checking prefers the reusable global Mathlib workspace at
`~/lean-workspaces/mathlib-v4.20-global` when it exists, via
`lake env lean --json`. If no workspace is discovered, the benchmark uses bare
`lean --json`. An explicit `--lean-workspace` is strict: an invalid path or
missing `lake` makes the metric unavailable instead of silently changing the
evaluation environment.

BEq+ uses the official LeanInteract implementation. The installed
`lean-interact` dependency supplies the Lean REPL API, while its BEq+ example
must be available from the upstream repository:

```bash
git clone https://github.com/augustepoiroux/LeanInteract.git .external-tools/LeanInteract
```

Set `VCG_LEANINTERACT_REPO` to use a checkout elsewhere. The adapter converts
the dataset's proposition-valued `def problem_spec` into a theorem statement,
then invokes LeanInteract's upstream bidirectional `beq_plus` proof search in
the selected Mathlib workspace. `--lean-beq-command` remains available as an
explicit external-command override.

LeanScorer is an LLM judge and is never enabled from ambient cloud variables.
Set `VCG_LEANSCORER_PROVIDER=vertex_claude` explicitly, or configure all three
of `VCG_LEANSCORER_API_KEY`, `VCG_LEANSCORER_BASE_URL`, and
`VCG_LEANSCORER_MODEL` for an OpenAI-compatible endpoint.

Lean metrics use separate practical minimum wall-clock budgets because their
costs differ substantially: typechecking 60 seconds, BEq+ 180 seconds, GTED
300 seconds, and LeanScorer 300 seconds total. Override
them with `VCG_LEAN_TYPECHECK_TIMEOUT_SEC`, `VCG_LEAN_BEQ_TIMEOUT_SEC`,
`VCG_LEAN_GTED_TIMEOUT_SEC`, and `VCG_LEANSCORER_TOTAL_TIMEOUT_SEC`.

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

Configuration comes from `ANTHROPIC_VERTEX_PROJECT_ID`,
`ANTHROPIC_VERTEX_REGION`, and `ANTHROPIC_DEFAULT_SONNET_MODEL`, with local
default values when these are unset.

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
