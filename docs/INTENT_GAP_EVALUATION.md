# Evaluating the intent gap

The benchmark's primary target is the fidelity of a generated formal
specification to natural-language intent. Implementation and proof correctness
are separate targets: verifying an implementation against a specification does
not establish that the specification expresses the user's requirements.

## Evaluation contract

For each task, retain the original intent, its assumptions and ambiguities,
the generated specification, and independently curated evaluation evidence.
Keep evaluation-only references and tests out of the generation input. A
reference specification is an interpretation of intent, not an unquestionable
semantic definition of the natural-language text.

For an agreed input domain D, let R(x, y) describe acceptable behavior under
the curated interpretation and C(x, y) describe the candidate postcondition.
Under-specification admits a witness with R false and C true;
over-specification rejects a witness with R true and C false. These directional
checks must use the same domain and context. Preconditions need their own
evaluation: a candidate must not improve its apparent correctness by excluding
inputs the user required it to handle. Inputs outside the required domain may
be unspecified rather than forbidden; adjudicate that distinction per task.

## Current evidence and its limits

| Existing signal | Evidence it supplies | Claim it cannot establish alone |
| --- | --- | --- |
| Typechecking | Artifact elaborates in the configured language environment | Intent fidelity or consistency |
| Normalized exact match, signature F1, logical-atom F1 | Textual or structural agreement with a reference | Semantic equivalence or requirement coverage |
| Positive-test recall | Acceptance of supplied expected outputs | Acceptance of all intended behavior |
| Negative-test rejection | Rejection of supplied unexpected outputs | Rejection of all forbidden behavior |
| Behavioral balanced accuracy | Equal-weight summary of the two test classes | Coverage of the input domain or natural-language requirements |
| BEq+, GTED, LeanScorer and Dafny equivalence adapter | Adapter-specific comparison evidence | An unconditional proof of agreement with natural-language intent |
| ProofGen metrics | Evidence about proofs of fixed statements | Correctness of the statement's interpretation of intent |

The current Lean VERINA behavioral path evaluates the postcondition on supplied
inputs. A separate `required_input_recall` metric now tests explicit paired
preconditions on those required inputs; forbidden-input assessment and general
declaration extraction remain unimplemented. The behavioral path's historical
`proved` status denotes success on the bundled finite tests, not a universal
soundness or completeness theorem. Optional tools that are missing or time out
must remain unavailable/unknown; they are neither counterexamples nor successes.

`nonvacuity_analysis` currently exists as a static helper in the fast-metric
module but is not emitted by `compute_fast_metrics`. Even if exposed, absence
of a syntactic warning would not prove satisfiability or non-vacuity.

## Required extensions and acceptance evidence

The following are requirements for closing the evaluation gaps, not claims of
features already implemented.

| Requirement | Acceptance evidence |
| --- | --- |
| Requirement-level coverage | Curated atomic requirements linked to independently checked witnesses, formal obligations, or explicit human adjudication; unassessed requirements remain unknown |
| Precondition fidelity | Separate required-input and explicitly forbidden-input checks, including a candidate that excludes all required inputs |
| Directional semantic assessment | Separate candidate-implies-reference and reference-implies-candidate results under a shared context, with proof, counterexample, timeout, and unsupported outcomes distinguished |
| Consistency and vacuity assessment | Satisfiability/witness checks where supported, plus adversarial cases with false preconditions, constant predicates, contradictions, and dropped requirements |
| Metric calibration | Held-out, human-reviewed aligned and misaligned candidates, including equivalent rewrites and subtle boundary errors; report false positives and false negatives per metric |
| Evidence-aware reporting | Every semantic result identifies its oracle, scope, provenance, availability, and supporting witness or proof artifact where available |
| Reproducible comparisons | Fixed task splits and budgets, tool/model versions, paired candidate evaluation, per-source coverage and uncertainty, and separate generation/tool failures |

Do not collapse these dimensions into an uncalibrated intent-fidelity score.
Report a profile of results and coverage. Finite tests support empirical claims
on their tested cases; machine-checked implications support formal claims
relative to their assumptions; reference alignment remains conditional on the
reference's fidelity to intent.

## Calibration example

Intent: for any integer input x, return an integer y strictly greater than x.
The curated relation is y > x on all integers.

| Candidate relation | Expected assessment |
| --- | --- |
| y > x | Aligned |
| x < y | Aligned despite a syntactic rewrite |
| y >= x | Under-specified; y = x is a forbidden behavior it permits |
| y = x + 1 | Over-specified relative to the relation; excludes other permitted outputs |
| True | Under-specified |
| False | Over-specified and has no output witness |
| y > x with precondition x > 0 | Excludes required inputs; postcondition-only tests cannot establish full alignment |

For this example, over-specification measures departure from the intended
relation. A deterministic implementation returning x + 1 can still satisfy
that relation. Task curation must explicitly decide whether specification
equivalence or an acceptable refinement is the evaluation target.

The authored controls in `scripts/calibrate_intent_gap.py` exercise this example
through the real Lean fast-metric pipeline and write expected scores, observed
scores, and metric details to JSON. Run it with `--lean-workspace` pointing to
a prepared Mathlib workspace and `--out` naming the result file. It returns a
nonzero exit code for mismatches or unavailable scores. These synthetic controls
are not independent human adjudication or an accuracy estimate on real tasks.
