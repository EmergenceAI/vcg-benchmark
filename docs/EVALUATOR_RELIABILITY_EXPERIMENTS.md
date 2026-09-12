# Evaluator reliability experiment protocol

Scope: saved generations only; no manuscript work, publication figures, new model calls, or LLM scoring. Original run files are read-only. Replays use fresh output directories and record source/evaluator SHA256 hashes.

## Contract extraction

The user selected a shared contract representation plus a Lean helper. `contracts.py` preserves declaration text, recognizes attributed pre/post pairs, retains helper dependencies, and selects named specification entrypoints before considering a unique compatible declaration. Ambiguous entrypoints, unsupported scopes, and incompatible signatures remain unavailable. It does not claim that these candidates are malformed Lean. A previously recorded typecheck result is historical evidence, not a fresh validation.

The Lean helper elaborates wrappers and synthesizes executable `Decidable` instances. Dependent predicates require an actual checked proof of the candidate precondition on each concrete input. No admission, unsafe declaration, guessed witness, or guessed quantifier bound is used. Simple leading input quantifiers can be specialized only with an emitted Lean Iff.rfl equivalence check. This specialization is recorded separately from postcondition quantifier conversions. An input-only leading implication guard is recognized conservatively for implementation-parameterized contracts; predicates with more complex guard structure remain unavailable for recall. Constant-output functions are used to instantiate implementation parameters, matching the legacy finite-output protocol; this is not a general equivalence test for arbitrary implementations or specifications observing other input calls.

Original candidate, extracted declarations, selected entrypoint, wrapper source, and transformation list are recorded. Unsupported quantifiers are not translated. Bounded quantifiers execute only when Lean already supplies a decision procedure; adding any translation requires a checked equivalence proof and regression controls first.

## Lean Post2Exe adaptation

Source: [VeriContest, sections 3.3 and 5.2, Appendix A.4](https://arxiv.org/pdf/2605.08553) and its [official Post2Exe implementation](https://github.com/HIPREL-Group/VeriContest/tree/main/post2exe).

VeriContest executes generated postconditions on positive and negative examples using Verus-to-Rust conversion. This adaptation instead executes Lean predicates using Lean's checked decidability machinery. It uses the saved VERINA expected/unexpected outputs, not VeriContest's test corpus or mutation generator. It is an adaptation, not a reproduction of VeriContest's scores or conversion coverage.

Positive acceptance is accepted positive cases / positive cases. Negative rejection is rejected negative cases / negative cases. All-tests pass requires every positive accepted and every negative rejected. Per-case outcomes and execution coverage are retained. Existing positive_test_recall, negative_test_rejection, and verina_pass_at_1 fields are compatibility names for this single behavioral path; do not count them as independent competing metrics. The balanced accuracy is their descriptive mean. Historical soundness/completeness status names do not establish universal proofs.

Compiler, extraction, incomplete-output and timeout failures are unavailable, never semantic counterexamples. The current batch execution is conservative: an unsuccessful compilation invalidates the batch, even if Lean emitted some earlier case messages.

## Required-input recall

For the ordered bundled input list I = [x_1, ..., x_N], required_input_recall = round((sum_i 1[P_candidate(x_i)]) / N, 6). Duplicate entries retain their original multiplicity. The score requires complete candidate-precondition execution; it is not normalized over only successful executions.

VeriContest Appendix A.4 motivates the reference-to-candidate obligation forall x, P_reference(x) implies P_candidate(x). It is NOT the source of this exact locally named finite metric. Our finite-input recall cannot establish the universal implication, test rejection of all inadmissible inputs, or establish correctness of the natural-language intent.

When reference-precondition execution is supported, validate every bundled input. Any rejected reference input produces an explicit inconsistency and an unavailable score. Otherwise retain an explicit unknown eligibility status alongside the legacy finite-list score. Unknown eligibility is not proof that the supplied inputs are admissible.

## Exclusions and replay gate

LeanScorer is not_needed_for_this_experiment. The experiment's all selection excludes it, disabled batch runs skip its evaluator, and dashboards omit its tile, selector entry and summary column, including historical numeric values. Stored historical results remain unchanged; other unavailable metrics remain visible.

Run scripts/replay_evaluator_experiments.py with a fresh --out directory. Use --transport lsp on a prepared server to reuse the warmed Mathlib environment; --transport cli retains individual compiler source files. It first records the complete extraction inventory, then checks the configured Mathlib environment, then real Lean controls. Five paired tasks are selected by lowest SHA256(20260911:task_id), excluding VERINA demonstrations verina_basic_15 and verina_basic_44. --full adds the remaining paired tasks only after the gates pass. A failed environment/control gate prevents cohort replay and records the blocker instead of fabricating results.
