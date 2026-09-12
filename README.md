# VCG Benchmark

VCG Benchmark is a local evaluation harness for formal-language generation
agents. It supports Dafny and Lean 4 SpecGen, Lean 4 ProofGen, black-box
subprocess agents, paper-grounded metrics, dataset audits, JSON/Markdown
reports, and static HTML dashboards.

The primary research target is the fidelity of generated specifications to
natural-language intent. The [intent-gap evaluation contract](docs/INTENT_GAP_EVALUATION.md)
maps current metrics to the evidence they provide and identifies the remaining
requirements for assessing that fidelity.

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

Install Python 3.13+ and Git, clone this repository, then run:

```bash
python3.13 scripts/bootstrap_external_tools.py --dev --verify
```

On Windows use `py -3.13 scripts/bootstrap_external_tools.py --dev --verify`.
This creates `.venv`, installs the tested Python dependency versions, clones
pinned external tools, installs project-local Lean 4.20 through elan, downloads
the matching Mathlib cache, and verifies isolated warm Lean checks. It does not
make model API calls. Add `--with-leanaide` to build its separate Lean 4.22
environment, or `--with-leanflow` to install that optional agent.

The CLI discovers `.runtime/elan` and `.external-tools/mathlib-v4.20.0` automatically.
Existing explicit runtime environment settings and `--lean-workspace` remain
supported. See [fresh-machine setup](docs/SETUP.md) for prerequisites, partial
setup commands, memory requirements, and verification, and
[Git synchronization](docs/GIT_WORKFLOW.md) for Windows/server collaboration.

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

Run the bundled LeanAide-versus-one-pass-model comparison with:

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

The loader returns an `EvalTask` containing an `agent_task: AgentTask`, the
reference answer, provenance, and private evaluation metadata. Evaluators use
`EvalTask`; both sequential and batched runners pass only `AgentTask` to agents.
`SubprocessAgent.run` rejects `EvalTask` rather than serializing private data.

The `agent-task-v2` stdin payload contains `task_id`, `backend`, `language`,
`stage`, `input`, `source_dataset`, `source_id`, `metadata`, and the optional
runner-owned `generation_max_tokens` control. It never includes `reference`
or the former `output` alias. Source identifiers are routing fields.

Metadata is deny-by-default: VERINA receives only its typed signature (with
nested parameter fields explicitly selected), CLEVER its function signature,
and VeriCoding its output-kind hint. Unknown metadata, tests, rejected inputs,
QA annotations, and evaluator workspace paths stay private. Public context
already present in `input` is preserved. New sources or context fields require
an explicit review and addition to `agent_metadata` in `tasks.py`.

This is a breaking agent protocol change. Use `eval_task.agent_task.to_json()`
for agent input, and `eval_task.to_json()` only for private evaluation records.
The changed task fingerprints invalidate older checkpoints/generation caches;
use a new run directory for experiments under this boundary. Existing results
are not retroactively certified as leakage-free.

This boundary controls harness-supplied data, not filesystem/network access.
Upstream adapters still use their source repositories; isolating tool-using
agents from local dataset answers requires a separate sandbox policy.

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

### Reproducible local setup

External repositories and their immutable Git revisions are recorded in
`external-tools.toml`. Recreate all checkouts under `.external-tools`, create
the project-local `.venv`, install this project with its upstream SpecGen
dependencies, and install the CLEVER packages with:

```bash
python scripts/bootstrap_external_tools.py
```

Use `--tools-only` to update only the pinned repositories or `--venv-only` to
create/update only the Python environment. The external repositories, virtual
environment, and evaluation caches are intentionally ignored by Git; the TOML
manifest and bootstrap script are the tracked reproduction record.

On Windows, run upstream VERINA commands in UTF-8 mode so its dataset loader
does not use the legacy system code page:

```powershell
$env:PYTHONUTF8 = "1"
```

The bootstrap intentionally omits CLEVER's unused `matplotlib==3.9.0` reporting
dependency and ITP's `editdistance` extension, which has no Python 3.13 Windows
wheel. Those packages are not exercised by the SpecGen adapters.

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

- `scripts/claude_vertex_agent.py`: one-pass Dafny SpecGen through the
  configured model provider (the historical filename is retained).
- `scripts/claude_vertex_lean_agent.py`: stage-aware Lean SpecGen and ProofGen
  through the configured model provider (the historical filename is retained).
- `scripts/leanaide_agent.py`: benchmark protocol bridge for a LeanAide HTTP
  server, defaulting to `http://127.0.0.1:7654` and `translate_def`.
- `scripts/leanaide_vertex_server.py`: local LeanAide server wrapper backed by
  the configured model provider (the historical filename is retained).

### Model provider configuration

OpenAI is the default model provider for all bundled generation agents. Keep
the API key outside the repository and expose it through the standard
`OPENAI_API_KEY` environment variable:

```bash
# Current shell only (recommended for ad-hoc runs)
export OPENAI_API_KEY='your-api-key'

# Optional overrides
export OPENAI_MODEL='gpt-5.6'
export OPENAI_REASONING_EFFORT='medium'
```

In PowerShell, set the current process environment without writing the secret
to a repository file:

```powershell
$env:OPENAI_API_KEY = 'your-api-key'
$env:OPENAI_MODEL = 'gpt-5.6'
```

For persistent local use, store the key in an OS credential manager or secret
manager and inject it into the process. Do not commit it to `.env`, shell
scripts, configuration files, or run metadata. `OPENAI_BASE_URL` may select a
compatible gateway; it defaults to `https://api.openai.com/v1`.

The retained Claude-on-Vertex configuration can still be selected explicitly:

```bash
export VCG_LLM_PROVIDER='claude_vertex'
export ANTHROPIC_VERTEX_PROJECT_ID='your-project'
export VCG_CLAUDE_VERTEX_REGION='us-east5'
export ANTHROPIC_DEFAULT_SONNET_MODEL='claude-sonnet-4-6'
```

That legacy path uses `GOOGLE_OAUTH_ACCESS_TOKEN` or
`gcloud auth print-access-token`. `VCG_LLM_PROVIDER` accepts `openai` (the
default) or `claude_vertex`.

### Upstream VERINA, CLEVER, and LeanFlow SpecGen

Two source-restricted adapters execute benchmark-author code instead of local
prompt rewrites:

- `scripts/verina_vertex_specgen_agent.py` invokes VERINA's upstream DSPy
  generator, standard demonstrations, cleaners, and Lean renderer. It uses the
  configured provider, defaulting to OpenAI.
- `scripts/clever_vertex_specgen_agent.py` invokes CLEVER's upstream
  `SpecGeneratorTool` and reads its published system and few-shot prompt files.
  Only its model transport is replaced by the configured OpenAI/Claude Vertex
  message bridge.
- `scripts/leanflow_specgen_agent.py` preserves LeanFlow's upstream document
  formalization workflow. It turns each task into a disposable project-local
  TeX source, invokes `leanflow workflow formalize`, and returns every new or
  changed Lean source through the same JSON subprocess interface. Unlike the
  one-shot generators, this is a stateful agent workflow and is expected to be
  substantially slower per item.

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
git clone https://github.com/epfl-lara/LeanFlow.git .external-tools/LeanFlow
git -C .external-tools/LeanFlow checkout d4eccaa6628c718030cd0d641a87c93a3b781157

.venv/bin/pip install dspy==3.1.2 prefect==3.4.1 litellm loguru 'google-cloud-aiplatform>=1.92.0'
.venv/bin/pip install -e .external-tools/clever --no-deps
.venv/bin/pip install 'copra-theorem-prover>=1.4.0' 'itp-interface>=1.4.0' 'dataclasses-json==0.5.7'
.venv/bin/pip install -e .external-tools/clever-prover --no-deps
.venv/bin/pip install -e .external-tools/LeanFlow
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

.venv/bin/vcg-bench run \
  --backend lean --stage specgen --source-dataset sunblaze-ucb/verina \
  --max-cases 1 --out-dir .eval-runs/leanflow-openai-smoke \
  --agent-name leanflow-upstream --agent-version d4eccaa \
  --agent .venv/bin/python scripts/leanflow_specgen_agent.py
```

LeanFlow is routed to the benchmark's OpenAI configuration by mapping
`OPENAI_BASE_URL`, `OPENAI_API_KEY`, and `OPENAI_MODEL` to its `custom`
OpenAI-compatible provider. The adapter forces LeanFlow's existing
`codex_responses` API mode for this route because current OpenAI reasoning
models do not support function tools plus `reasoning_effort` on Chat
Completions. `VCG_LEANFLOW_API_MODE=chat_completions` is available only for a
compatible custom gateway. `VCG_LEANFLOW_MODEL` overrides the model. Advanced
users can select another native LeanFlow provider with
`VCG_LEANFLOW_PROVIDER` and `VCG_LEANFLOW_MODEL`; that explicit route is not
the benchmark's retained Claude-on-Vertex transport. The default disposable
project is LeanFlow's upstream `DocFormalizationDemo`; set
`VCG_LEANFLOW_TEMPLATE_PROJECT` to a prepared compatible project to reuse a
local Lake cache. `LEANFLOW_AGENT_TIMEOUT_SEC` defaults to 1800 seconds.

VERINA retains an output budget of 10,000 tokens and CLEVER retains 5,000.
Their upstream temperatures are recorded but are not sent to current OpenAI
reasoning models unless `OPENAI_SEND_TEMPERATURE=1`; Claude Vertex retains the
original temperatures of 1.0 and 0.75. Adapter-specific overrides are
`VERINA_MAX_OUTPUT_TOKENS`, `VERINA_TEMPERATURE`,
`CLEVER_MAX_OUTPUT_TOKENS`, and `CLEVER_TEMPERATURE`. The former
`*_VERTEX_*` names remain supported as fallbacks.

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

The reverse comparison is available too: `verina_vertex_specgen_agent.py`
remains VERINA's native entry point and shared generation core, while
`verina_vertex_clever_specgen_agent.py` adapts CLEVER's public description and
function signature into VERINA's input shape. It uses VERINA's pinned
demonstrations, generator, parser, and renderer; references and test cases are
not passed to the agent. This minimal adapter currently accepts CLEVER
signatures in `def name(arg : Type, ...) -> Type` form and records
`signature_adapter=verina-clever-public-signature-v1`. The experiment runner
selects both cross-dataset adapters automatically for `--agents clever,verina
--sources clever,verina`.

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

### Fixed worker pools for Lean SpecGen comparisons

`scripts/run_lean_specgen_comparison.sh` disables LeanScorer and defaults to
6 generation workers, 4 local validation workers, 4 Lean typecheck workers,
2 BEq+ workers, and 2 GTED workers. Override these using
`VCG_GENERATION_WORKERS`, `VCG_VALIDATION_WORKERS`, `VCG_TYPECHECK_WORKERS`,
`VCG_BEQ_WORKERS`, and `VCG_GTED_WORKERS` respectively. Direct CLI runs expose
`--generation-workers` and `--validation-workers` alongside the existing metric
worker flags. Pools parallelize rows within each phase; phases and configurations
remain ordered, so worker limits do not multiply across configurations.
Generation submissions are bounded by the pool size. On failure, in-flight calls
finish and successful outputs are checkpointed before the error is raised.
Resuming reuses successful generations without repeating API calls.

### Selected experiment runs

LeanFlow is available as `--agents leanflow` on both sources after installing
the optional LeanFlow dependencies (`--with-leanflow` during setup). For a small
standalone trial: `python run_exps.py --agents leanflow --sources verina --sample-cases 1 --generation-workers 1`.

Activate the project virtual environment (with upstream agent dependencies and
Lean tools installed), configure the provider credentials, then run:

```sh
python run_exps.py --agents leanaide,verina,clever,prompted_baseline --sources verina,clever
```

This uses all rows **per source**, runs every supported pair,
and writes checkpoints, reports, and a combined dashboard under `.eval-runs/`.
VERINA-on-CLEVER is explicitly skipped because the upstream VERINA adapter
requires native inputs; CLEVER-on-VERINA uses the existing cross-dataset adapter.
All metrics except LeanScorer are enabled by default. Pool defaults are generation 6, validation 4, typecheck 4,
BEq+ 2, and GTED 2; override with the corresponding `--*-workers` flags.

Use `--dry-run` to inspect the exact sampled task IDs without API calls,
`--sample-cases 5` for a small run, or `--all-cases` for all selected source rows.
Use `--out-dir .eval-runs/my-experiment` and repeat the same command to resume.
`--phase generation` saves outputs only; `--phase metrics` evaluates saved outputs.
The default `--phase all` finishes generation before metric evaluation.
LeanAide requires a ready endpoint at `LEANAIDE_URL` (default localhost:7654);
add `--start-leanaide` to start/reuse the project's persistent local server.
The server stays available after experiments. Agent/source configurations run
in order, with bounded row concurrency inside each phase.

`python run_exps.py` now defaults to all rows from `verina,clever` and agents
`baseline,clever,verina` (`baseline` aliases `prompted_baseline`).
The default metrics are `typecheck,fast,verina,beq,gted` (LeanScorer excluded). Use
`--metrics typecheck,gted` for just those evaluation phases. `--metrics all`
explicitly enables LeanScorer as well. Metric groups are `typecheck`, `fast`
(deterministic similarity metrics), `verina` (behavioral validation plus its
shared fast metrics), `beq`, `gted`, and `leanscorer`. Unselected expensive
phases are skipped, not merely hidden from reports. Signal coverage is derived
when both typecheck and GTED are available. Use a new output directory when
changing the experiment selection.

To add an agent without invoking completed agents, use the **same output directory**
and select only the new agent:

```sh
python run_exps.py --agents leanaide --sources verina,clever --out-dir .eval-runs/my-experiment --start-leanaide
```

Keep the original sample/seed and metric options (e.g. `--sample-cases 20` if
that run sampled 20 rows). The plan is extended and the dashboard retains
previously evaluated agents. Repeating the full agent selection also reuses
successful generation checkpoints when the agent/model identity matches.
Omitting `--out-dir` creates a new experiment with no cached candidates.
Changing provider/model, generation settings, agent code, or command/interpreter
paths can invalidate generation reuse; adding an agent alone does not.

LeanFlow records native agent input/output tokens and estimated Sol costs in
`generation-attempts.jsonl`, including failed attempts. Summarize a run with:

```sh
python scripts/leanflow_usage.py .eval-runs/my-experiment
```

This reports recorded native usage, not a complete bill: auxiliary calls and
responses without usage can be absent. Sol estimates use $4/M input and $20/M
output (standard uncached pricing verified September 11, 2026); other models
have no assumed price. No spend cap is enforced. Existing unmetered runs cannot
be reconstructed from these records.
