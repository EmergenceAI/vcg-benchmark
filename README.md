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
| SpecGen | Lean 4 | 6,073 | typecheck, fast structural metrics, VERINA tests, BEq+, GTED, LeanScorer |
| ProofGen | Lean 4 | 504 | proof validity, safety, concision, structure |

Datasets live under `datasets/` and share the schema:

```text
input, output, language, stage, source_dataset, source_split, source_id,
task_family_id, license, metadata_json
```

ProofGen metric provenance and limitations are in
[PROOFGEN_METRICS.md](PROOFGEN_METRICS.md).
Lean SpecGen metric definitions and VERINA evaluator semantics are in
[LEAN_SPECGEN_METRICS.md](LEAN_SPECGEN_METRICS.md).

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
them. Use `--disable-beq`, `--disable-gted`, and `--disable-leanscorer` to skip
those adapters and
`--abort-on-auth-error` to stop immediately on Vertex/gcloud auth failures.
Lean SpecGen uses the checkpointed batch engine by default: generation remains
sequential, then typechecking runs with bounded parallelism while BEq+ and GTED
reuse persistent Lean servers. Checkpoints under `<out-dir>/.checkpoints`
resume missing work after manifest validation. Successful model answers are
fsync'd immediately to `<out-dir>/generations.jsonl`; inspect that cache without
changing it using `vcg-bench inspect-generation-cache --run-dir <out-dir>`.
Only successful generations are written to that durable cache. Generation
failures remain in `generation-attempts.jsonl` for diagnosis and are retried on
the next invocation automatically.
Metrics-only runs include tasks with missing generations as explicit failed
predictions (using their recorded attempt error), so comparison reports and
dashboards retain the full task denominator instead of aborting.
The checkpointed Lean SpecGen runner atomically republishes `results.jsonl`,
`summary.json`, and `summary.md` after each metric phase. Metrics in later
phases are represented as unavailable with reason `pending_metric_phase`, so a
dashboard can be rebuilt while BEq+, GTED, or LeanScorer is still running.
Use `--generation-only` and then `--metrics-only` to run the two resumable
stages independently. Use `--legacy-sequential` for
the original row-by-row evaluator; tune batching with `--typecheck-workers`,
`--beq-workers`, `--gted-workers`, and `--gted-batch-size`. Unavailable
checkpoint records are retried on resume unless unavailability is intentional
(for example disabled LeanScorer or absent VERINA metadata).

Pass `--refresh` to `vcg-bench run` to discard the selected run's cached
generations and metric checkpoints and regenerate them. The default remains
resumable; refresh is scoped to the supplied `--out-dir`.
For `scripts/run_lean_specgen_comparison.sh`, set
`LEAN_REFRESH_GENERATION_CACHE=1` to refresh both agent generation caches.

Run the bundled LeanAide-versus-prompted-Claude comparison with:

```bash
scripts/run_lean_specgen_comparison.sh
```

To pay LeanAide's Mathlib startup cost once and reuse the warmed process across
multiple comparison runs, start it separately:

```bash
.venv/bin/python scripts/leanaide_server_ctl.py start
```

`start` waits until the service is ready. Subsequent comparison runs detect and
reuse it instead of starting and stopping their own server. Inspect or stop the
persistent process with:

```bash
.venv/bin/python scripts/leanaide_server_ctl.py status
.venv/bin/python scripts/leanaide_server_ctl.py logs
.venv/bin/python scripts/leanaide_server_ctl.py stop
```

Use `start --no-wait` to return immediately while Mathlib warms in the
background; `status` reports `starting` until the service is ready. Server
output and lifecycle state live under `.eval-runs/leanaide-server/`.

Optional positional arguments are sample count, random seed, run name, and
source dataset. For example, pass `sunblaze-ucb/verina` as the fourth argument
to populate VERINA behavioral metrics. The script reuses a ready LeanAide
server, or starts a run-owned one when no server is available,
evaluates both agents on the same Lean SpecGen sample with LeanScorer disabled,
writes `comparison.tsv`, and builds a dashboard with chart and comparison-table
tabs. LeanAide is launched through `lake env lean --run
leanaide_process.lean`, which reuses Lake's compiled dependency cache without
requiring a large native-link step.

The full cross-dataset profile is `lean-specgen-common-v1`. It emits only
`typecheck_ok`, `normalized_exact_match`, `signature_f1`, `logical_atom_f1`,
`beq`, `gted`, and `signal_coverage_cell`; timing stays diagnostic metadata,
and non-vacuity, LeanScorer, and VERINA-only metrics are excluded. Run the
all-row, preflighted workflow with:

```bash
scripts/run_lean_specgen_full_common.sh
```

Generation summaries include token totals and an estimated Vertex cost. The
comparison script defaults to 3 USD per million input tokens and 15 USD per
million output tokens; override `VCG_VERTEX_INPUT_USD_PER_MILLION` and
`VCG_VERTEX_OUTPUT_USD_PER_MILLION` for your current contract.

The full workflow runs the fast structural reference-projection preflight by
default. Compiling every reference is optional because it is substantially
slower; enable it with `LEAN_PREFLIGHT_COMPILE=1` and tune parallelism with
`LEAN_PREFLIGHT_WORKERS`.

By default, a genuine agent failure with no generated candidate is cached and
blocks the run. To retain such rows, continue the remaining generations, and
report their metrics as unavailable, explicitly set
`LEAN_ALLOW_PERMANENT_GENERATION_FAILURES=1`.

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
- Lean SpecGen full/source-specific profile: typechecking; normalized exact
  match; signature and logical atom F1; VERINA positive/negative behavioral scores,
  soundness/completeness statuses and pass@1; `beq`, `gted`, `leanscorer`, and
  `signal_coverage_cell`.
- Lean SpecGen common profile: the seven cross-dataset metrics listed above,
  with no non-vacuity, LeanScorer, or VERINA behavioral columns.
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

The bundled Lean SpecGen comparison script intentionally uses much larger
budgets (30 minutes for typechecking, 60 minutes for BEq+/VERINA, and two hours
per GTED batch) and keeps LeanScorer disabled. Agent generation remains
sequential; only local metric evaluation is parallelized.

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
`ANTHROPIC_VERTEX_PROJECT_ID`, `VCG_CLAUDE_VERTEX_REGION`, and
`ANTHROPIC_DEFAULT_SONNET_MODEL` as needed. `VCG_CLAUDE_VERTEX_REGION`
defaults to `us-east5`; it deliberately overrides Claude Code's possible
`ANTHROPIC_VERTEX_REGION=global`, which is not a valid regional Anthropic
publisher `rawPredict` endpoint.

### Upstream VERINA and CLEVER SpecGen

Two source-restricted adapters execute benchmark-author code instead of local
prompt rewrites:

- `scripts/verina_vertex_specgen_agent.py` invokes VERINA's upstream DSPy
  generator, standard demonstrations, cleaners, Lean renderer, and native
  `vertex_ai` provider.
- `scripts/clever_vertex_specgen_agent.py` invokes CLEVER's upstream
  `SpecGeneratorTool` and reads its published system and few-shot prompt files.
  Only its Bedrock/OpenAI model transport is replaced by the Claude Vertex
  message bridge.

Exact repositories, commits, and entry points are pinned in
`upstream-specgen-lock.json`. Revision drift is rejected unless
`VCG_ALLOW_UPSTREAM_DRIFT=1` is explicitly set.

```bash
git clone https://github.com/sunblaze-ucb/verina.git .external-tools/verina
git -C .external-tools/verina checkout d12090a87619cbfcc43b83a8cb08f6deda1ecea8
git clone https://github.com/trishullab/clever.git .external-tools/clever
git -C .external-tools/clever checkout 7d0e80f5b35383126148267c8bfbbd6fe8ff2309
git clone https://github.com/trishullab/clever-prover.git .external-tools/clever-prover
git -C .external-tools/clever-prover checkout 99593c2e983a233e51e6f1d3a29b8b5224050e4b

.venv/bin/pip install dspy==3.1.2 prefect==3.4.1 litellm loguru 'google-cloud-aiplatform>=1.92.0'
.venv/bin/pip install -e .external-tools/clever --no-deps
.venv/bin/pip install 'copra-theorem-prover>=1.4.0' 'itp-interface>=1.4.0' 'dataclasses-json==0.5.7'
.venv/bin/pip install -e .external-tools/clever-prover --no-deps
```

The final `--no-deps` avoids CLEVER's unrelated `matplotlib==3.9.0` reporting
pin, which lacks a Python 3.13 wheel; the SpecGen path does not use matplotlib.

```bash
.venv/bin/vcg-bench run \
  --backend lean --stage specgen --source-dataset sunblaze-ucb/verina \
  --out-dir .eval-runs/verina-upstream-vertex \
  --agent-name verina-upstream-vertex --agent-version d12090a \
  --agent .venv/bin/python scripts/verina_vertex_specgen_agent.py

.venv/bin/vcg-bench run \
  --backend lean --stage specgen --source-dataset amitayusht/clever \
  --out-dir .eval-runs/clever-upstream-vertex \
  --agent-name clever-upstream-vertex --agent-version 99593c2 \
  --agent .venv/bin/python scripts/clever_vertex_specgen_agent.py
```

VERINA retains upstream defaults of 10,000 output tokens and temperature 1.0;
CLEVER retains 5,000 and 0.75. Adapter-specific overrides are
`VERINA_VERTEX_MAX_TOKENS`, `VERINA_VERTEX_TEMPERATURE`,
`CLEVER_VERTEX_MAX_TOKENS`, and `CLEVER_VERTEX_TEMPERATURE`.

To evaluate CLEVER's exact upstream prompt/tool/parser on VERINA, use the
separately named cross-dataset adapter. It changes only the input signature
shape and records `signature_adapter=clever-verina-signature-v1`:

```bash
.venv/bin/vcg-bench run \
  --backend lean --stage specgen --source-dataset sunblaze-ucb/verina \
  --out-dir .eval-runs/lean-specgen-verina-comparison-test2/clever-on-verina \
  --agent-name clever-upstream-on-verina \
  --agent-version 99593c2-cross-v1 \
  --agent .venv/bin/python scripts/clever_vertex_verina_specgen_agent.py
```

## Repository Map

```text
src/vcg_benchmark/
  agents.py                  subprocess agent boundary
  cli.py                     command-line interface
  datasets.py, tasks.py      dataset loading and task normalization
  reports.py                 execution and JSON/Markdown reports
  metrics/
    __init__.py              stable backend/stage dispatch API
    catalog.py               public metric definitions and metadata
    dafny/
      specgen.py             Dafny SpecGen metric computation
      adapters/
        veriequiv.py         VeriEquiv external integration
    lean/
      specgen.py             Lean SpecGen metric computation
      fast.py                deterministic structural/quality metrics
      verina.py              VERINA behavioral evaluation
      proofgen.py            Lean ProofGen metrics and proof assembly
      batch.py               checkpoint-friendly Lean SpecGen evaluation
      adapters/              BEq+, GTED, and LeanScorer integrations/workers
  dafny.py, lean.py          language checking and diagnostics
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

When adding a metric, place it in the appropriate backend/stage package and
update its public name list, catalog, tests, and dashboard direction metadata
together.
