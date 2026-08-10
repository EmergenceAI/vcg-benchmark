# MOSAIC Benchmark Architecture Plan

**MOSAIC** stands for **Metric-Oriented, Source-Aware, Adapter-Isolated
Comparisons**.

## 1. Purpose

Refactor the benchmark into a publication-grade orchestrator that:

1. generates an immutable answer from each agent exactly once per task and
   generation configuration;
2. evaluates that answer with the dataset's native or closest defensible
   evaluator;
3. applies cross-dataset metrics only when an explicit compatibility contract
   is satisfied;
4. distinguishes model failures, evaluator failures, missing infrastructure,
   and metric inapplicability;
5. reports benchmark-native and cross-benchmark results without implying that
   unlike metrics are interchangeable.

The central principle is:

> Common generation and provenance; source-aware evaluation; explicit metric
> applicability.

## 2. Scientific claims the architecture should support

The finished system should make it possible to state precisely:

- which dataset revision and split was evaluated;
- which agent, model, prompt, decoding configuration, and provider produced
  each answer;
- which Lean, Mathlib, and evaluator revisions were used;
- whether an evaluator is official, adapted, or locally reconstructed;
- which rows were eligible for each metric and why;
- how many eligible rows were successfully evaluated;
- whether a missing score means not applicable, unavailable, failed, or timed
  out;
- whether an aggregate is dataset-native, macro-averaged, micro-averaged, or
  computed over a compatibility-defined subset;
- whether the experiment can be reproduced without repeating paid generation.

## 3. Non-goals

MOSAIC should not:

- force every dataset into one semantic artifact format;
- force every metric to produce a value for every row;
- silently repair agent answers before scoring;
- interpret evaluator incompatibility as agent failure;
- combine unlike benchmark scores into an undocumented overall percentage;
- allow metric debugging to trigger new LLM calls;
- describe a reconstructed evaluator as an official benchmark evaluator.

## 4. High-level architecture

```text
Dataset registry
      |
      v
Canonical task identities
      |
      v
Agent generation orchestrator
      |
      v
Immutable generated-artifact store
      |
      +--------------------+
      |                    |
      v                    v
Dataset-native        Cross-dataset
evaluators            metric adapters
      |                    |
      +---------+----------+
                |
                v
Structured result/event store
                |
                v
Source-aware reports and dashboards
```

## 5. Core domain objects

### 5.1 Dataset descriptor

Each source declares:

- stable source ID;
- upstream URL and revision;
- license;
- local loader version;
- task and reference artifact shapes;
- official train/validation/test split semantics;
- default Lean and Mathlib environment;
- native evaluator adapter;
- supported native metrics;
- known limitations.

### 5.2 Canonical task

The common task record should contain only facts that can be normalized without
changing benchmark semantics:

- stable task ID;
- dataset and split;
- upstream source ID;
- natural-language input;
- raw reference artifact;
- raw source metadata;
- content fingerprint;
- optional typed signature;
- optional positive and negative tests;
- optional implementation or proof context.

Dataset-specific fields remain namespaced rather than being forced into a
universal schema.

### 5.3 Generation specification

The generation cache key must include:

- agent name and adapter version;
- provider and exact model ID;
- system and user prompt hashes;
- decoding parameters;
- tool policy;
- agent executable or source fingerprint;
- relevant environment configuration;
- task content fingerprint.

### 5.4 Generated artifact

Store:

- exact request or a reproducible request representation;
- exact raw provider response;
- extracted answer;
- token usage;
- latency and retry history;
- stop reason;
- model and provider metadata;
- error details;
- generation fingerprint;
- timestamps.

Generated artifacts are immutable. A corrected prompt or model creates a new
generation identity instead of overwriting an old answer.

### 5.5 Evaluator descriptor

Every evaluator declares:

- evaluator ID and version;
- upstream provenance;
- official/adapted/reconstructed status;
- supported datasets and artifact shapes;
- Lean/Mathlib/toolchain requirements;
- preprocessing behavior;
- produced metrics;
- timeout and resource policy;
- deterministic or stochastic status.

### 5.6 Metric applicability contract

Every metric declares machine-checkable prerequisites. Examples:

- VERINA behavioral metrics require a typed signature plus positive and
  negative fixtures.
- BEq+ requires reference and prediction artifacts projectable to
  proposition-valued Lean statements.
- GTED requires supported top-level declarations that can elaborate under its
  declared environment.
- Standalone typechecking requires a declared compilation header and workspace.

Applicability is determined before invoking the evaluator.

## 6. Result-state model

Replace the current available/unavailable distinction with:

- `scored`: metric produced a valid result;
- `not_applicable`: prerequisites are not satisfied for this row;
- `unavailable`: prerequisites are satisfied, but the evaluator or dependency
  is not installed or configured;
- `generation_failed`: the agent did not produce an answer;
- `evaluation_failed`: the evaluator malfunctioned or rejected its own input
  unexpectedly;
- `timed_out`: the evaluator exceeded its budget;
- `invalid_artifact`: the candidate is within scope but syntactically or
  semantically invalid according to the evaluator;
- `cancelled`: execution was intentionally stopped.

Each non-scored state includes a stable reason code and diagnostic payload.

## 7. Evaluation tracks

### 7.1 Dataset-native track

Each dataset is evaluated with its native or closest defensible suite.

Initial targets:

- VERINA: positive-test recall, negative-test rejection, behavioral balanced
  accuracy, soundness status, completeness status, and VERINA pass@1.
- CLEVER: identify and wrap the official evaluator or document the exact
  reconstructed alternative.
- AlgoVeri: identify its intended Lean checking and semantic metrics.
- VeriCoding: identify its intended reference and validation workflow.

No native metric is automatically promoted to a corpus-wide metric.

### 7.2 Universal operational track

Metrics that can be defined consistently under a fixed platform:

- response produced;
- provider success;
- latency;
- input/output token usage;
- truncation;
- parseability;
- placeholder and trusted-declaration annotations;
- exact artifact length and structural statistics.

### 7.3 Controlled Lean-platform track

Apply only after defining one explicit shared environment:

- standalone typecheck under a pinned Lean/Mathlib workspace;
- diagnostic categories;
- declaration extraction;
- normalized exact match;
- signature comparison;
- logical-atom comparison;
- conservative non-vacuity checks.

Reports must state that these are MOSAIC platform metrics, not necessarily
native benchmark metrics.

### 7.4 Compatibility-subset semantic track

BEq+, GTED, and similar metrics run only on rows satisfying their applicability
contracts. Report:

- eligible rows;
- successfully scored rows;
- state counts for unscored rows;
- metric aggregate over successfully scored rows;
- coverage relative to both eligible and total rows.

## 8. Adapter boundaries

Use four adapter types:

1. `DatasetAdapter`: loads and fingerprints source tasks.
2. `AgentAdapter`: produces immutable generated artifacts.
3. `EvaluatorAdapter`: invokes a native or external evaluation suite.
4. `MetricAdapter`: computes a named metric under a declared applicability
   contract.

Adapters communicate through versioned records, not imports of each other's
internal functions.

External repositories should be pinned by revision and accessed through
isolated adapters. Their native files should not be modified unless a patch is
explicitly vendored and documented.

## 9. Execution and caching

### 9.1 Generation phase

- Run independently of metrics.
- Retry transient provider failures with capped exponential backoff and jitter.
- Never mark an empty/error response as a completed generation.
- Persist each successful response atomically.
- Support resume and cache audit.
- Permit exporting a generation bundle for offline evaluation.

### 9.2 Evaluation phase

- Consume only stored generated artifacts.
- Never invoke an LLM unless the evaluator is explicitly categorized as an
  LLM-based metric.
- Persist each row/metric result immediately.
- Resume at row/metric granularity.
- Permit evaluator versions to change without invalidating generation caches.
- Permit metrics to be recomputed from an immutable answer bundle.

### 9.3 Cache separation

Use independent stores:

```text
generations/<generation-fingerprint>/<task-id>.json
evaluations/<evaluator-fingerprint>/<generation-fingerprint>/<task-id>.json
reports/<report-specification-fingerprint>/
```

## 10. Reporting policy

### 10.1 Primary tables

Publish one table per dataset using its native metrics.

### 10.2 Cross-dataset tables

For each shared metric, show:

- score;
- total rows;
- eligible rows;
- scored rows;
- coverage;
- counts by non-scored state.

Example:

```text
GTED mean: 0.71
eligible: 5,812 / 6,073
scored: 5,740 / 5,812
coverage: 94.5% of all rows
```

### 10.3 Aggregation

If an overall comparison is required:

- prefer dataset-level macro averages;
- report per-dataset results alongside the aggregate;
- document weighting;
- normalize only when the interpretation is defensible;
- include sensitivity analysis for alternative weighting;
- never treat `not_applicable` as zero.

### 10.4 Provenance

Every report includes a machine-readable experiment manifest and a concise
methodology appendix suitable for a paper or presentation.

## 11. Validation strategy

For each adapter:

- golden tests from upstream examples;
- malformed-input tests;
- applicability boundary tests;
- timeout and dependency-failure tests;
- version/provenance assertions;
- a small reference-answer audit;
- agreement checks against upstream reported behavior where possible.

Before a large paid run:

1. audit all references;
2. run both agents on a stratified sample from every dataset;
3. run every applicable evaluator;
4. inspect unavailable/failure reason distributions;
5. confirm cache resume without provider calls;
6. verify token accounting and cost estimates;
7. freeze manifests and revisions.

## 12. Publication methodology

The formal write-up should distinguish:

- native benchmark evaluation;
- MOSAIC-controlled platform evaluation;
- compatibility-subset evaluation;
- reconstructed metrics;
- LLM-judged metrics.

Threats to validity should cover:

- differing benchmark environments;
- imperfect artifact projection;
- finite behavioral fixtures;
- metric coverage variation;
- dataset overlap and contamination;
- prompt sensitivity;
- stochastic provider behavior;
- unavailable upstream evaluators.

## 13. Migration plan

### Phase 0: Freeze and document

- Stop expanding the universal metric dictionary.
- Preserve current results and code as a baseline.
- Inventory datasets, evaluators, metrics, and external revisions.

### Phase 1: Separate generation

- Introduce immutable generation records and fingerprints.
- Add robust retry and truncation handling.
- Export/import answer bundles.
- Prove that metric recomputation causes zero provider calls.

### Phase 2: Introduce applicability and result states

- Add evaluator and metric descriptors.
- Add compatibility predicates.
- Replace overloaded unavailable/error states.
- Update schemas and dashboards.

### Phase 3: Native dataset evaluators

- Implement one adapter at a time.
- Start with VERINA because its fixtures are already available.
- Add CLEVER, AlgoVeri, and VeriCoding after validating upstream intent.

### Phase 4: Controlled shared metrics

- Define the shared Lean environment.
- Repair and validate typecheck, signature, logical-atom, and non-vacuity
  metrics.
- Add BEq+ and GTED as compatibility-subset tracks.

### Phase 5: Reporting overhaul

- Add dataset-native tabs.
- Add cross-dataset coverage tables.
- Add provenance and failure-state views.
- Generate publication-ready CSV/JSON/Markdown artifacts.

### Phase 6: Reproducibility release

- Pin external revisions and environments.
- Package manifests and answer bundles.
- Add a one-command offline evaluation workflow.
- Write the methodology and threats-to-validity documentation.

## 14. Decision gates

Do not proceed to the next phase until:

- Phase 1: resuming or changing metrics cannot repeat paid generation.
- Phase 2: every missing score has an unambiguous state and reason.
- Phase 3: native adapters pass upstream-derived golden tests.
- Phase 4: shared metrics report eligibility and have audited projections.
- Phase 5: dashboards cannot silently average incompatible populations.
- Phase 6: a second machine can reproduce reports from stored answer bundles.

## 15. First implementation slice

The recommended first slice is deliberately narrow:

1. freeze a stratified 40-row task set, 10 per source;
2. implement immutable generation bundles and fingerprints;
3. implement the expanded result-state model;
4. make VERINA the first native evaluator adapter;
5. move typecheck and fast structural metrics into the controlled shared track;
6. make BEq+ and GTED opt-in compatibility-subset evaluators;
7. produce a dashboard showing native results, shared results, and coverage
   separately;
8. verify complete offline metric recomputation.

This slice tests the architecture without committing to a full rewrite.

## 16. Repository strategy

Prefer an incremental overhaul of the current repository initially. Create a
new repository only if Phase 1 reveals that existing task, runner, and reporting
abstractions cannot be separated without pervasive compatibility shims.

The decision checkpoint should occur after the immutable generation bundle and
one native evaluator are working. At that point compare:

- changed lines and remaining coupling in the current repository;
- complexity of a clean implementation;
- migration cost for existing dashboards, adapters, and tests;
- reproducibility risk.

## 17. Future reference

Use either of these phrases:

- **MOSAIC plan**
- **MOSAIC Benchmark Architecture Plan**

They refer to this source-aware benchmark-orchestration design.
