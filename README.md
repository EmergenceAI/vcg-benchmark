# VCG Benchmark

VCG Benchmark is a local evaluation harness for formal-language generation
agents. It supports Dafny and Lean 4 SpecGen, Lean 4 ProofGen, black-box
subprocess agents, paper-grounded metrics, dataset audits, JSON/Markdown
reports, and static HTML dashboards.

Language tools and research metric implementations are optional. Missing
infrastructure is reported as an unavailable metric with a structured reason
instead of aborting the whole run.

## Benchmarks

| Stage | Backend | Bundled rows | Main signals |
| --- | --- | ---: | --- |
| SpecGen | Dafny | 2,050 | typecheck, verification, VeriEquiv |
| SpecGen | Lean 4 | 6,073 | typecheck, BEq+, GTED, LeanScorer |
| ProofGen | Lean 4 | 504 | proof validity, safety, concision, structure |

Datasets live under `datasets/` and share the schema:

```text
input, output, language, stage, source_dataset, source_split, source_id,
task_family_id, license, metadata_json
```

ProofGen metric provenance and limitations are in
[PROOFGEN_METRICS.md](PROOFGEN_METRICS.md).

## Setup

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
Pass `--lean-workspace` to force a specific Lake workspace.

## CLI

```bash
.venv/bin/vcg-bench --help
.venv/bin/vcg-bench run --help
.venv/bin/vcg-bench audit-dataset --help
.venv/bin/vcg-bench list-metrics --help
.venv/bin/vcg-bench dashboard --help
```

Commands:

- `run`: invoke an agent and compute metrics.
- `audit-dataset`: evaluate references through the same metric path.
- `list-metrics`: print the public metric contract.
- `dashboard`: visualize one or more run directories or `results.jsonl` files.

Common run options include `--backend`, `--stage`, `--dataset-root`,
`--max-cases`, `--sample-cases`, `--random-seed`, repeatable
`--source-dataset`, `--timeout-sec`, `--out-dir`, and `--agent-timeout-sec`.

## Run Examples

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
  --backend lean --stage specgen --sample-cases 20 --random-seed 20260723 \
  --out-dir .eval-runs/lean-specgen-sample \
  --agent-name my-agent --agent-version v1 \
  --agent .venv/bin/python path/to/agent.py
```

Use the same `--sample-cases` and `--random-seed` across agents for paired
comparisons. Progress bars are on by default; use `--no-progress` to disable
them. Use `--disable-leanscorer` to skip the LLM-backed LeanScorer adapter and
`--abort-on-auth-error` to stop immediately on Vertex/gcloud auth failures.
Lean SpecGen uses the checkpointed batch engine by default: generation remains
sequential, then typechecking runs with bounded parallelism while BEq+ and GTED
reuse persistent Lean servers. Checkpoints under `<out-dir>/.checkpoints`
resume missing work after manifest validation. Use `--legacy-sequential` for
the original row-by-row evaluator; tune batching with `--typecheck-workers`,
`--beq-workers`, and `--gted-batch-size`.

Run the bundled LeanAide-versus-prompted-Claude comparison with:

```bash
scripts/run_lean_specgen_comparison.sh
```

Optional positional arguments are sample count, random seed, and run name. The
script starts the LeanAide server, evaluates both agents on the same Lean
SpecGen sample, writes `comparison.tsv`, and builds a dashboard.

### Lean ProofGen

```bash
.venv/bin/vcg-bench run \
  --backend lean --stage proofgen --max-cases 10 \
  --out-dir .eval-runs/lean-proofgen-10 \
  --agent-name my-proof-agent --agent-version v1 \
  --agent .venv/bin/python path/to/proof_agent.py
```

ProofGen agents receive fixed theorem context in `input`. They may return a
completion beginning with `by` or `:= by`, helper declarations followed by a
column-zero final `by`, or a complete Lean source artifact. VeriSoftBench
kernel checking requires the original repository named by `metadata.lean_root`;
without it, static proof-quality metrics are still reported but `proof_valid`
is unavailable.

## Agent Protocol

For each task, the harness writes one JSON object to agent stdin. Important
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

Top-level metric families:

- Dafny SpecGen: `typecheck_ok`, `verify_ok`, `equivalence_score`.
- Lean SpecGen: `typecheck_ok`, `beq`, `gted`, `leanscorer`,
  `signal_coverage_cell`.
- Lean ProofGen: `proof_valid`, `pass_at_1`, placeholder safety, proof size,
  helper structure, reference comparison, and proof-token reduction.

Every result includes `metric_details` with availability, failure reasons,
diagnostics, raw adapter output, and assembled ProofGen source where relevant.

## Optional Integrations

- LeanInteract BEq+: install or clone the official implementation and set
  `VCG_LEANINTERACT_REPO`; override with `--lean-beq-command` or
  `VCG_LEAN_BEQ_COMMAND`.
- GTED: configure the official `XiaoyangLiu-sjtu/GTED` checkout or pass
  `--lean-gted-command` / `VCG_LEAN_GTED_COMMAND`.
- LeanScorer: enable explicitly with `VCG_LEANSCORER_PROVIDER=vertex_claude`,
  or set `VCG_LEANSCORER_API_KEY`, `VCG_LEANSCORER_BASE_URL`, and
  `VCG_LEANSCORER_MODEL`; override with `--lean-leanscorer-command`.
- VeriEquiv: configure the local VeriEquivBench checkout for Dafny equivalence
  scoring.

Lean metric defaults use practical minimum budgets of 60 seconds for
typechecking, 180 seconds for BEq+, and 300 seconds for GTED and LeanScorer.
Override them with `VCG_LEAN_TYPECHECK_TIMEOUT_SEC`,
`VCG_LEAN_BEQ_TIMEOUT_SEC`, `VCG_LEAN_GTED_TIMEOUT_SEC`, and
`VCG_LEANSCORER_TOTAL_TIMEOUT_SEC`.

Refresh LeanScorer in existing result files with
`scripts/recompute_leanscorer.py` without rerunning agents.

## Reports And Dashboards

Each run or audit directory contains:

- `results.jsonl`: row-level predictions, references, metrics, metadata,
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

Multiple result paths compare agents in one view. The dashboard writes
`index.html` and `dashboard-data.json` and needs no web server.

## Baseline Agents

- `scripts/claude_vertex_agent.py`: one-pass Dafny SpecGen through Claude on
  Vertex AI.
- `scripts/claude_vertex_lean_agent.py`: stage-aware Lean SpecGen and ProofGen
  through Claude on Vertex AI.
- `scripts/leanaide_agent.py`: benchmark protocol bridge for a LeanAide HTTP
  server, defaulting to `http://127.0.0.1:7654` and `translate_def`.
- `scripts/leanaide_vertex_server.py`: local LeanAide server wrapper backed by
  Claude on Vertex AI.

The Vertex scripts use `gcloud auth print-access-token`. Configure
`ANTHROPIC_VERTEX_PROJECT_ID`, `ANTHROPIC_VERTEX_REGION`, and
`ANTHROPIC_DEFAULT_SONNET_MODEL` as needed.

## Repository Map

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
