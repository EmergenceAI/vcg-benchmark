# CLEVER / VERINA Lean SpecGen corpus audit

Audit snapshot: 2026-09-08, with native compilation follow-up. **All 350 exported rows received a single-assistant static screen and native typechecks.** Of the exports, 346 pass and four CLEVER rows fail; all 350 pinned upstream contracts pass. [REFERENCE_TYPECHECKS.md](REFERENCE_TYPECHECKS.md) records the results. This is a review inventory, not a certified benchmark release or independent human adjudication.

The audit covers the five requested questions: public-input recoverability, supplied types/helpers, target kind, reference compilation, and task/demo overlap. It does not change the dataset, agent prompts, references, or scoring exclusions.

## Results

| Finding | CLEVER | VERINA | Total |
|---|---:|---:|---:|
| Rows screened | 161 | 189 | 350 |
| Public contract needs clarification | 45 | 26 | 71 |
| No obvious public-contract conflict in this screen | 116 | 163 | 279 |
| Reference semantic/type concern | 86 | 28 | 114 |
| Detected source helpers/types absent from public context | 16 | 1 | 17 |
| Native-version exported contracts accepted | 157 | 189 | 346 |
| Native-version exported contracts rejected | 4 | 0 | 4 |
| Native-version upstream contracts accepted | 161 | 189 | 350 |
| Exact known VERINA-adapter demonstration overlap | 0 | 2 | 2 |

Categories overlap. “Needs clarification” includes editorial/type contradictions, missing edge-case policies and potentially underdetermined contracts; it does not mean every flagged task is impossible. “No obvious conflict” means only that this screen found none. The 114 reference concerns are hypotheses requiring adjudication, except for the five specific counterexamples below. They are not 114 proven defective references.

**Recoverability.** Every row's public description and exported reference were read, together with the public signature metadata. Findings distinguish public ambiguity from a bad hidden answer: a clear prompt can have a defective reference. Examples include VERINA row 171, whose prose specifies a Boolean/integer pair while the signature returns `Option Nat`; row 331 similarly conflicts between a pair and `Option Char`. Row 327 leaves rounding underdetermined while the reference chooses floor division. Row 237 initially looked like an Int/Option type error; native Lean 4.18 accepts it by coercing the integer side to `some`. That suspicion is now disproved, while its unencoded complexity requirement remains a separate concern. Some concerns are only interface cleanup, such as prose saying Array while typed metadata says List.

**Context.** All 161 CLEVER public payloads supply a source-language signature rather than the precise Lean implementation-binder signature. Sixteen references additionally need helpers absent from the public payload: fifteen use `Imports.AllImports` helpers, and row 61 uses the source-local `check_derivative` definition. VERINA supplies typed signatures; row 279 (`verina_basic_104`) names a custom `Map` without providing its structure and operations. The other 188 have no omitted `task_aux` block detected by this check. This is a lexical/source-section dependency screen, not a complete Lean name-resolution analysis. Some reference helpers could be replaced by an agent's independently defined equivalent; their absence does not automatically make the mathematical problem unrecoverable.

The repair should publish an explicit Lean signature, imports/environment contract and necessary answer-free type declarations through `AgentTask`. Keep reference-specific predicates, solutions and evaluator metadata private. Review each helper before making it public; blindly copying reference helpers can reintroduce answer leakage.

**Target kind.** CLEVER's 161 targets are implementation-parameterized predicates: `problem_spec` takes a function and its inputs and constrains the output. VERINA's 189 targets contain a precondition and postcondition, sometimes with auxiliary definitions. These are distinct interfaces. The current harness projection of VERINA references does not certify the complete pre/post pair. Neither source in this audit is a proof-generation task, and compilation alone would not establish semantic adequacy.

## Confirmed reference counterexamples

[reference_counterexamples.lean](reference_counterexamples.lean) copies the five exported CLEVER declarations verbatim and proves acceptance of a wrong output, without `sorry`, `admit` or new axioms:

| Audit row | Task | Wrong output accepted |
|---|---|---|
| 0 | Detect a sufficiently close pair | `true` for an empty input |
| 7 | Filter strings containing a substring | `[]` for `["abc"]` and `"a"` |
| 12 | Return the longest input string | `some "x"` for `["long"]` |
| 44 | Triangle area | `999` for base 2 and height 3 |
| 71 | Check palindrome and weight capacity | `false` for `[1]` at capacity 1 |

Lean 4.20.0 accepted all five proofs in one file (exit code 0; two deprecation warnings). [counterexample_results.json](counterexample_results.json) records the command, output and source hash. These prove that the exact exports accept those outputs under 4.20; they do not certify compilation in CLEVER's native 4.24 environment. The witnesses establish pointwise underconstraint, not that each constant function is a correct implementation on every input.

## Compilation and source provenance

| Local upstream snapshot | Commit | Native Lean / Mathlib |
|---|---|---|
| CLEVER | `7d0e80f5b35383126148267c8bfbbd6fe8ff2309` | 4.24.0 |
| VERINA | `d12090a87619cbfcc43b83a8cb08f6deda1ecea8` | 4.18.0 |
| CLEVER-Prover prompts | `99593c2e983a233e51e6f1d3a29b8b5224050e4b` | prompt inspection only |

The inspected upstream checkouts had no tracked modifications. Corpus SHA-256 is `acdf7817a2d846dffba45d7116190aedf00c8a5fc2ad16e0741eea44369037c3`. Each row records input, private-reference, public-payload and source-file hashes.

The persistent-session rerun completed all 350 Lean/Mathlib 4.20 harness projections: **290 passed, 60 failed, zero timeouts** (CLEVER 145/16; VERINA 145/44). This supersedes the initial interrupted four-worker run. These projections are diagnostic artifacts, not native compilation certificates. [REFERENCE_TYPECHECKS.md](REFERENCE_TYPECHECKS.md) records the separate native exported-contract and upstream-contract results, including unresolved checks and failure diagnostics. **Initialization timeouts are not reference failures.**

Text comparison found 20 CLEVER and 62 VERINA exports differing from the corresponding source specification sections. VERINA's narrower comparison found 15 postcondition bodies and 4 precondition bodies absent verbatim after comment/whitespace normalization, spanning 17 rows. Auxiliary-code, comment and formatting differences can explain some mismatches; these counts must not be reported as semantic corruption counts. Full diffs are in [source_differences.json](source_differences.json).

Some differences do change the contract. CLEVER row 20's native source adds a distinctness guard to its distance comparison and requires two occurrences for an equal-valued pair. VERINA row 200's export selects the first value that eventually repeats; its pinned source instead compares second-occurrence indices. For `[1,2,2,1]`, those select 1 and 2 respectively. Establish which source revision the benchmark intends to represent before replacing exports; a newer upstream is not automatically the benchmark's intended ground truth.

The native checker embeds each exported reference using its source declaration signatures and necessary source context. It checks the full VERINA precondition, postcondition and auxiliaries, and checks the corresponding upstream contract separately. It preserves predicate bodies, hoists imports, and supplies source helpers only when the export does not already contain them. Commands, diagnostics, local admissions/axioms, dependency revisions and artifact hashes are recorded. These checks do not certify the agent-visible context or prove that the contract matches its English description.

## Duplicates and demonstrations

[duplicates.json](duplicates.json) reports normalized exact-text groups and ten lexical candidate pairs. [family_review.json](family_review.json) records 35 reviewed semantic/related families and proposed split policies. This is not an exhaustive semantic-clone detector.

- Exact public-input pairs: rows 183/316 (LCS length) and 227/268 (maximum natural-number list).
- Repeated families include seven LIS-length variants, several integer swaps and triples, sorting, merging, majority elements and palindrome tasks.
- Source-ID collisions occur at 8/9, 55/60 and 114/115. Do not use source ID alone to establish identity.
- Exact reference text is insufficient for deduplication: rows 206/322 share a body but have UInt8 versus Int signatures, and row 263's LIS output is Int while other identical bodies have Nat outputs.
- The actual VERINA adapter's `FEWSHOT_IDS` includes `verina_basic_15` (row 187) and `verina_basic_44` (row 293). Exclude these from that adapter's scored rows: 187 VERINA rows remain before other eligibility or deduplication decisions. This exclusion is method-specific, not a universal removal from the corpus.
- CLEVER-Prover's three inspected demonstrations have no exact full-input match. Its `find_magnitude` example shares the absolute-value task with VERINA row 240; related-task exposure needs an explicit cross-source policy. No exact match does not establish freedom from contamination.

Keep related families together across development/test splits and retain source-level scores. Avoid deleting all near matches automatically: representation, domain and contract variants can be scientifically useful.

## Row-level evidence and disposition

[rows.md](rows.md) provides a readable entry for every row, covering all five questions and individual review notes. [rows.jsonl](rows.jsonl) adds the complete public payload and private reference. **These audit files are evaluator-side material and must not be supplied to generation agents.** [review_notes.json](review_notes.json) contains the hash-bound static judgments; [summary.json](summary.json) contains the counts and provenance.

Rows accepted in both native tracks carry `hold_pending_adjudication`; rejected exports carry `hold_native_reference_rejected`. Any unfinished native check retains `hold_pending_native_validation_and_adjudication`. No final eligible count is asserted. For a release, repair/confirm the five witnessed defects, reconcile source revisions and rejected exports, resolve the 71 clarification flags and omitted public interfaces, and obtain independent review. Admit clean tasks under a written policy; place unresolved intent variants in a labeled diagnostic set and publish row-level reasons. Apply demonstration exclusions and family-aware splitting after that policy is fixed.

## Reproduction

From the repository root, using the checked-out source snapshots and current Python environment:

```powershell
.venv/Scripts/python.exe -X utf8 scripts/audit_lean_specgen_core.py
.venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -p test_core_corpus_audit.py -v
```

The first command regenerates the machine-readable inventory, source diffs, duplicate scans and readable row report from the saved review notes. It does not repeat semantic judgment or run paid agents. Hash checks reject stale judgments when the prompt, reference or public signature changes.

Optional `--check-counterexamples` reruns the five witnesses in the local portable 4.20 environment. Optional `--compile-compat` checks harness projections with persistent sessions and 60-second per-row limits; these results are separate from native validation. Successful/failed compatibility results are cached by artifact hash. Neither option downloads or provisions native dependencies. Native reproduction commands and results are in [REFERENCE_TYPECHECKS.md](REFERENCE_TYPECHECKS.md).
