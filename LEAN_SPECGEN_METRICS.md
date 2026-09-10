# Lean SpecGen metric definitions

Lean SpecGen reports inexpensive deterministic signals alongside the existing
BEq+, GTED, LeanScorer, and Signal-Coverage metrics.

## Taxonomy: measurement and evidence

Each of the 16 public metrics has a measurement family and separate structured
input requirements in `metrics/lean/taxonomy.py`. These are exported in the
report catalog as `family`, `inputs`, `method`, `evidence_scope`,
`execution_group`, and `depends_on`. Existing `metric_type` still denotes the
value shape (boolean, numeric, categorical); `category` retains legacy display
labels. Scheduling groups such as `fast` are not measurement families.

| Family | Metrics | Needs a reference spec? | Other evidence / method |
| --- | --- | --- | --- |
| Validity | `typecheck_ok` | No | Candidate and Lean environment; elaboration/typechecking |
| Reference similarity | `normalized_exact_match`, `signature_f1`, `logical_atom_f1` | Yes | Deterministic text/token comparisons |
| Reference similarity | `gted` | Yes | Generalized tree edit similarity through the GTED adapter |
| Reference equivalence | `beq` | Yes | Bidirectional proof search on projected statements, with an identical-statement shortcut |
| Behavioral: input acceptance | `required_input_recall` | No | Explicit candidate precondition, task signature, required inputs, Lean execution |
| Behavioral: output acceptance/rejection | `positive_test_recall`, `negative_test_rejection` | No | Candidate postcondition, task signature, labeled positive/negative examples, Lean execution |
| Behavioral: summaries | `behavioral_balanced_accuracy`, `soundness_status`, `completeness_status`, `verina_pass_at_1` | No | Derived from the same finite behavioral checks |
| Intent alignment | `leanscorer` | No | Natural-language intent and candidate; configured Mathesis LLM judge |
| Derived diagnostic | `signal_coverage_cell` | Yes, indirectly | Crosses `typecheck_ok` with thresholded `gted` |
| Telemetry | `evaluation_time_sec` | Not an independent comparison | Wall-clock duration of the structural/behavioral execution group |

These requirements describe the built-in adapters. Custom scoring commands can
consume additional fields (including a reference passed in their payload).
Reference-free does not mean oracle-free: behavioral metrics need labeled
examples, and LeanScorer uses the natural-language intent as its target.
It also does not mean dataset-independent: current behavioral extraction is
VERINA-specific. Requirements document applicability; they do not introduce new
runtime gates or change existing missing-input handling.

Evidence strengths must remain separate:

- Successful typechecking establishes well-formedness, not intent fidelity.
- Text/token/GTED similarity is a proxy, not a proof of equivalence.
- Successful BEq+ establishes equivalence for the compared/projected statements;
  failed proof search is not by itself a counterexample or proof of inequivalence.
- Behavioral results cover only the bundled examples. Historical status `proved`
  does not mean universal soundness/completeness.
- LeanScorer is a probabilistic judgment, not a formal guarantee.
- Composite scores reuse their component evidence; they are not independent votes.
- No current metric universally proves that the reference itself matches the
  user's natural-language intent.

## Code organization

| Module under `src/vcg_benchmark/metrics/lean/` | Responsibility |
| --- | --- |
| `taxonomy.py` | All public SpecGen metric classifications, inputs, dependencies, and scheduling groups |
| `reference_similarity.py` | Pure textual/signature/logical-atom comparison functions |
| `static_diagnostics.py` | Candidate-only non-vacuity helper; not a public scored metric |
| `preconditions.py` | Finite required-input acceptance checks |
| `verina.py` | Finite postcondition behavior checks and their summaries |
| `adapters/leaninteract.py` | Reference equivalence via BEq+ |
| `adapters/gted.py` | Reference tree similarity via GTED |
| `adapters/mathesis.py` | Natural-language alignment via LeanScorer |
| `fast.py` | Orchestrates structural and behavioral evaluation; retains old helper imports for compatibility |
| `specgen.py`, `batch.py` | Single-row/batched execution and result assembly |
| `projection.py` | Shared artifact adaptation for evaluators |
| `profiles.py` | Which metrics a run enables, independent of the taxonomy |

Typechecking uses the shared `src/vcg_benchmark/lean.py` runtime, also used outside
SpecGen. Public metric names, score formulas, profile membership, and existing
imports are preserved by this organization.

## Windows and Linux adapters

External metric commands execute without a shell. Quote paths containing spaces:
Windows commands use native double-quote/backslash rules; Linux commands retain
POSIX `shlex` quoting. Worker JSON is decoded as UTF-8 on both platforms.

`src/vcg_benchmark/processes.py` centralizes platform handling. Linux workers
retain isolated sessions and process-group termination. Windows workers use
process groups and `taskkill /T /F` to stop Lean/Lake descendants on timeout.
Cleanup waits are bounded. Persistent GTED uses a reader-thread queue for Windows
pipes and retains `select` on Linux. Restarted Windows workers receive fresh
queues so stale responses cannot be mistaken for the next evaluation.

`tests/test_processes.py` exercises native quoted commands, Unicode, descendant
cleanup, persistent responses, and timeout handling, plus the POSIX contracts.
Native process-tree tests require permission to terminate their own descendants;
a sandbox that blocks `taskkill` cannot validate that behavior.

## Fast reference and quality metrics

| Metric | Definition |
| --- | --- |
| `normalized_exact_match` | Equality after removing Markdown fences, comments, whitespace differences, and the first declaration name. |
| `signature_f1` | Multiset F1 over declaration-signature tokens. For body-only datasets such as VERINA, the task supplies the fixed signature. |
| `logical_atom_f1` | Multiset F1 over constants, predicates, and Whylogical/arithmetic operators after binder names are excluded. |
| `evaluation_time_sec` | Wall-clock time spent on this fast family, including behavioral evaluation when available. |

These are diagnostic metrics. In particular, text or token similarity does not
establish semantic equivalence, and the non-vacuity detector intentionally
reports only obvious static problems. The `nonvacuity_analysis` helper is not
currently emitted as a public fast metric.

## VERINA behavioral metrics

`required_input_recall` separately measures the fraction of bundled required
inputs accepted by the generated precondition for explicit
`precondition\n\npostcondition` artifacts. It records rejected input indices
and finite-test scope in metric details. Full declarations and postcondition-only
artifacts are unsupported by this extractor; tool failures and missing results
are unavailable. This score does not alter the historical postcondition-only
`verina_pass_at_1`, and does not assess forbidden inputs or universal coverage.

Use the default `lean-specgen-full-v1` profile for these behavioral and
precondition checks. The `lean-specgen-common-v1` profile deliberately excludes
dataset-specific behavioral metrics; its results alone cannot assess whether
candidate preconditions exclude the bundled required inputs.

Runtime validation is available in `PreconditionRuntimeTests` in
`tests/test_preconditions.py`. Set `VCG_TEST_LEAN_WORKSPACE` to a prepared
Mathlib workspace and put its matching Lean/Lake binaries on `PATH`, then run
that test module using the project Python environment. The runtime test uses
actual Lean output to check constant and boundary preconditions; without the
environment variable it is explicitly skipped. Unit-test success alone does
not establish runtime validation.

Bundled VERINA rows contain a typed function signature, valid inputs, expected
outputs, and unexpected outputs. The evaluator wraps the generated
postcondition as a Lean `Bool` predicate and evaluates every case in one Lean
process.

VERINA stores specifications as:

```text
<precondition>

<postcondition>
```

The behavioral tests use the postcondition. Dataset inputs are already chosen
to satisfy the precondition; separate rejected-input metadata is not counted
as an output-behavior test.

| Metric | Definition |
| --- | --- |
| `positive_test_recall` | Expected outputs accepted / expected outputs tested. |
| `negative_test_rejection` | Unexpected outputs rejected / unexpected outputs tested. |
| `behavioral_balanced_accuracy` | Mean of positive recall and negative rejection. |
| `completeness_status` | `proved` if all bundled positive cases pass, `refuted` otherwise. |
| `soundness_status` | `proved` if all bundled negative cases are rejected, `refuted` otherwise. |
| `verina_pass_at_1` | `1.0` iff both statuses are `proved`; otherwise `0.0`. |

Here `proved` means established by the bundled finite evaluator, matching
VERINA's test-based decision. It is not a theorem of unrestricted logical
equivalence. Rows without compatible signature and positive/negative metadata
report these metrics as unavailable (`None` and status `unavailable`), not as
failures.

The batched runner evaluates this family concurrently and checkpoints it in
`.checkpoints/fast.jsonl`.
