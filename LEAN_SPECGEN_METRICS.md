# Lean SpecGen metric definitions

Lean SpecGen reports inexpensive deterministic signals alongside the existing
BEq+, GTED, LeanScorer, and Signal-Coverage metrics.

## Fast reference and quality metrics

| Metric | Definition |
| --- | --- |
| `normalized_exact_match` | Equality after removing Markdown fences, comments, whitespace differences, and the first declaration name. |
| `signature_f1` | Multiset F1 over declaration-signature tokens. For body-only datasets such as VERINA, the task supplies the fixed signature. |
| `logical_atom_f1` | Multiset F1 over constants, predicates, and logical/arithmetic operators after binder names are excluded. |
| `nonvacuous` | Conservative rejection of constant `True`/`False`, placeholders, trusted declarations, unused declared binders, and omitted VERINA task variables. |
| `evaluation_time_sec` | Wall-clock time spent on this fast family, including behavioral evaluation when available. |

These are diagnostic metrics. In particular, text or token similarity does not
establish semantic equivalence, and the non-vacuity detector intentionally
reports only obvious static problems.

## VERINA behavioral metrics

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
