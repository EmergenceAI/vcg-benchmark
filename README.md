# VCG Benchmark

VCG Benchmark is a local evaluation harness for formal-language generation
agents. It currently supports Dafny and Lean 4 specification generation
(SpecGen), Lean 4 proof generation (ProofGen), black-box subprocess agents,
paper-grounded metrics, dataset audits, reports, and static HTML dashboards.

Language tools and research metric implementations are optional. If one is
missing, its metric returns `None` with a structured reason instead of aborting
the run.

## Supported benchmarks

| Stage | Backend | Bundled rows | Main signals |
| --- | --- | ---: | --- |
| SpecGen | Dafny | 2,050 | typechecking, verification, semantic equivalence |
| SpecGen | Lean 4 | 6,073 | typechecking, BEq+, GTED, LeanScorer |
| ProofGen | Lean 4 | 504 | proof validity, safety, concision, structure, reference comparison |

All datasets live under `datasets/` and share this CSV schema:

```text
input, output, language, stage, source_dataset, source_split, source_id,
task_family_id, license, metadata_json
```

The ProofGen split contains four Clever program-correctness tasks and 500
repository-scale VeriSoftBench obligations. Metric provenance and limitations
are documented in [`PROOFGEN_METRICS.md`](PROOFGEN_METRICS.md).

## Installation

Python 3.13 or newer is required.

```bash
/opt/homebrew/bin/python3.13 -m venv .venv
.venv/bin/python -m pip install -e .

dafny --version
lean --version
lake --version
```

Lean checking prefers `~/lean-workspaces/mathlib-v4.20-global` or
`~/lean-workspaces/mathlib-global`, then falls back to bare `lean --json`.
Passing `--lean-workspace` is strict: an invalid workspace makes checking
unavailable rather than silently changing the environment.

## CLI

```bash
.venv/bin/vcg-bench --help
.venv/bin/vcg-bench run --help
.venv/bin/vcg-bench audit-dataset --help
.venv/bin/vcg-bench list-metrics --help
.venv/bin/vcg-bench dashboard --help
```

- `run` invokes an agent and computes metrics.
- `audit-dataset` evaluates references through the same metric path.
- `list-metrics` prints the public metric contract.
- `dashboard` visualizes one or more result files.

Common options include `--backend`, `--stage`, `--dataset-root`,
`--max-cases`, repeatable `--source-dataset`, `--timeout-sec`, and
`--out-dir`. Agent calls have a separate `--agent-timeout-sec`.

## Running benchmarks

### Dafny SpecGen

```bash
.venv/bin/vcg-bench run \
  --backend dafny --stage specgen --max-cases 10 \
  --out-dir .eval-runs/dafny-specgen-10 \
  --agent-name my-agent --agent-version v1 \
  --agent .venv/bin/python path/to/agent.py
```

### Lean SpecGen

```bash
.venv/bin/vcg-bench run \
  --backend lean --stage specgen --max-cases 10 \
  --out-dir .eval-runs/lean-specgen-10 \
  --agent-name my-agent --agent-version v1 \
  --agent .venv/bin/python path/to/agent.py
```

Use `--sample-cases N --random-seed SEED` for a reproducible uniform sample
without replacement. Reusing the seed across agent runs selects the same rows.
Interactive CLI runs show an outer example progress bar and an inner metric
progress bar by default; pass `--no-progress` to disable them.

Run the complete LeanAide-versus-prompted-Claude comparison, including the
LeanAide server, local Lean metrics, a comparison table, and dashboard, with:

```bash
scripts/run_lean_specgen_comparison.sh
```

Optional positional arguments are sample count, random seed, and run name.
This study script disables the LLM-backed LeanScorer metric and passes
`--abort-on-auth-error`, so an expired Vertex/gcloud login stops the run before
metric computation rather than filling the remaining rows with `n/a`.

For other `vcg-bench run` workflows, `--disable-leanscorer` guarantees that the
LeanScorer adapter is not called, while `--abort-on-auth-error` enables the same
fail-fast authentication behavior.

### Lean ProofGen

```bash
.venv/bin/vcg-bench run \
  --backend lean --stage proofgen --max-cases 10 \
  --out-dir .eval-runs/lean-proofgen-10 \
  --agent-name my-proof-agent --agent-version v1 \
  --agent .venv/bin/python path/to/proof_agent.py
```

ProofGen agents receive the fixed theorem context in `input`. They may return a
completion beginning with `by` or `:= by`, helper declarations followed by a
column-zero final `by`, or a complete Lean source artifact. The harness
normalizes both bundled completion formats and adds the Mathlib header expected
by Clever.

VeriSoftBench kernel checking requires the original repository named by
`metadata.lean_root`. Without its workspace, static proof-quality metrics are
reported but `proof_valid` is unavailable.

## Agent protocol

For each task the harness writes one JSON object to agent stdin. Important
fields are `task_id`, `backend`, `language`, `stage`, `input`, `reference`,
`output`, and `metadata`. In task payloads, `output` is a compatibility alias
for `reference`.

Agents may print raw source text or JSON:

```json
{
  "output": "by rfl",
  "metadata": {"model": "example-model"}
}
```

A controlled failure can return an empty output and an `error` string. Agent
metadata is preserved in result rows and dashboard series.

## Metrics

List the exact emitted metrics and requirements:

```bash
.venv/bin/vcg-bench list-metrics --backend dafny --stage specgen --details
.venv/bin/vcg-bench list-metrics --backend lean --stage specgen --details
.venv/bin/vcg-bench list-metrics --backend lean --stage proofgen --details
```

### Dafny SpecGen

- `typecheck_ok`: Dafny parses, resolves, and typechecks the artifact.
- `verify_ok`: Dafny verifies the artifact.
- `equivalence_score`: ground-truth-free bidirectional VeriEquiv score.

### Lean SpecGen

- `typecheck_ok`: Lean elaborates the artifact.
- `beq`: LeanInteract BEq+ bidirectional symbolic equivalence.
- `gted`: Generalized Tree Edit Distance similarity.
- `leanscorer`: Mathesis LeanScorer semantic-consistency score.
- `signal_coverage_cell`: `TS`, `TO`, `SO`, `BF`, or `unavailable`, crossing
  typechecking with the already-computed GTED score at the paper-calibrated
  semantic-equivalence threshold of `0.5`. Summaries include cell counts,
  classified coverage, `TC = (TS + SO) / n`, and `SF = TS / n`.

### Lean ProofGen

- `proof_valid` and `pass_at_1`: Lean accepts the proof with no generated
  escape hatches.
- `no_proof_placeholders`: no `sorry`, `admit`, `axiom`, `opaque`, or bodyless
  helper theorem.
- `proof_token_count` and `proof_line_count`: concision signals.
- `helper_lemma_count` and `have_count`: proof-decomposition signals.
- `reference_proof_token_count` and `proof_token_ratio`: reference comparison.
- `proof_token_reduction`: ProofOptimizer-style reduction for valid proofs.

The Python API also exposes the unbiased
`estimate_pass_at_k(total_samples, correct_samples, k)` estimator. The current
CLI emits one attempt per task. Every result contains `metric_details` with
availability, failure reasons, diagnostics, raw adapter output, and assembled
ProofGen source.

## Optional research integrations

### LeanInteract BEq+

The installed `lean-interact` package provides the REPL API. Clone the official
BEq+ implementation alongside the project:

```bash
git clone https://github.com/augustepoiroux/LeanInteract.git \
  .external-tools/LeanInteract
```

Set `VCG_LEANINTERACT_REPO` for another location. Override the adapter with
`--lean-beq-command` or `VCG_LEAN_BEQ_COMMAND`.

### GTED

GTED uses the official `XiaoyangLiu-sjtu/GTED` implementation when configured.
An external scorer can be supplied through `--lean-gted-command` or
`VCG_LEAN_GTED_COMMAND`.

### LeanScorer

LeanScorer is never enabled from ambient cloud variables. Enable Vertex
explicitly:

```bash
export VCG_LEANSCORER_PROVIDER=vertex_claude
```

Or configure all three OpenAI-compatible endpoint variables:

```bash
export VCG_LEANSCORER_API_KEY=...
export VCG_LEANSCORER_BASE_URL=...
export VCG_LEANSCORER_MODEL=...
```

Use `--lean-leanscorer-command` for an external command. Refresh LeanScorer in
existing result files with `scripts/recompute_leanscorer.py` without rerunning
agents.

Lean metric defaults use practical minimum budgets of 60 seconds for
typechecking, 180 seconds for BEq+, and 300 seconds for GTED and LeanScorer.
Override them with `VCG_LEAN_TYPECHECK_TIMEOUT_SEC`,
`VCG_LEAN_BEQ_TIMEOUT_SEC`, `VCG_LEAN_GTED_TIMEOUT_SEC`, and
`VCG_LEANSCORER_TOTAL_TIMEOUT_SEC`.

## Dataset auditing

Audit references before running agents to separate dataset/toolchain issues
from model failures:

```bash
.venv/bin/vcg-bench audit-dataset \
  --backend dafny --stage specgen --max-cases 10 \
  --out-dir .eval-runs/dafny-audit

.venv/bin/vcg-bench audit-dataset \
  --backend lean --stage proofgen --max-cases 10 \
  --out-dir .eval-runs/lean-proofgen-audit
```

## Reports and dashboards

Each run/audit directory contains:

- `results.jsonl`: row-level predictions, references, metrics, agent metadata,
  errors, latency, and diagnostics.
- `summary.json`: grouped aggregates and the machine-readable metric catalog.
- `summary.md`: compact human-readable aggregates.

Generate a self-contained dashboard:

```bash
.venv/bin/vcg-bench dashboard \
  --results .eval-runs/lean-proofgen-10 \
  --out-dir .eval-runs/lean-proofgen-10/dashboard \
  --title "Lean ProofGen Metrics Dashboard"
```

Multiple result paths compare agents in one view. The dashboard renders boolean
metrics as percentages, numeric values as violin plots, categorical metrics as
proportions, and higher/lower-is-better arrows from the catalog. It writes
`index.html` and `dashboard-data.json` and needs no web server.

## Included baseline agents

### Claude on Vertex AI

- `scripts/claude_vertex_agent.py`: one-pass Dafny SpecGen.
- `scripts/claude_vertex_lean_agent.py`: stage-aware Lean SpecGen and ProofGen.

Both obtain a token with `gcloud auth print-access-token`, make one
deterministic request, return raw output without repair, and leave checking to
the metric layer. Configure `ANTHROPIC_VERTEX_PROJECT_ID`,
`ANTHROPIC_VERTEX_REGION`, and `ANTHROPIC_DEFAULT_SONNET_MODEL`.

```bash
.venv/bin/vcg-bench run \
  --backend lean --stage proofgen --max-cases 10 \
  --out-dir .eval-runs/claude-vertex-lean-proofgen-10 \
  --agent-name claude-vertex --agent-version one-pass-proofgen-v1 \
  --agent .venv/bin/python scripts/claude_vertex_lean_agent.py
```

### LeanAide

`scripts/leanaide_agent.py` bridges the protocol to a LeanAide HTTP server. It
defaults to `http://127.0.0.1:7654` and `translate_def`. Set `LEANAIDE_URL` for
another server and `LEANAIDE_API_TASK` to `translate_thm` or
`translate_thm_detailed`. The adapter uses an endpoint-specific SpecGen prompt;
set `LEANAIDE_PROMPT_STYLE=legacy_v1` only to reproduce the former shared
definition/theorem prompt in controlled comparisons.

For the Claude-on-Vertex LeanAide setup, run:

```bash
.venv/bin/python scripts/leanaide_vertex_server.py \
  --leanaide-repo .external-tools/LeanAide
```

The bridge disables retrieval examples, requests one deterministic response,
and exposes the endpoint used by `scripts/leanaide_agent.py`.

## Repository map

```text
src/vcg_benchmark/
  agents.py                  subprocess agent boundary
  cli.py                     command-line interface
  datasets.py, tasks.py      dataset loading and task normalization
  reports.py                 execution and JSON/Markdown reports
  metrics.py                 backend/stage dispatch
  dafny.py, lean.py          language checking and diagnostics
  dafny_metrics.py           Dafny SpecGen metrics
  lean_metrics.py            Lean SpecGen metrics
  lean_proofgen_metrics.py   Lean ProofGen metrics and proof assembly
  *_adapter.py, *_worker.py  optional research implementation bridges
  dashboard.py               static multi-run visualization
scripts/                     baseline agents and maintenance utilities
datasets/                    bundled splits and manifests
tests/                       unit, adapter, and integration tests
```

## Development

```bash
.venv/bin/python -m unittest discover -s tests -q
.venv/bin/python -m compileall -q src scripts tests
git diff --check
```

When adding a metric, update its computation module, public name list, catalog,
tests, and dashboard direction metadata together.
