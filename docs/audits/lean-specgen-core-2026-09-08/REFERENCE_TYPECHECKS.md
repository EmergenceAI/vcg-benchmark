# Reference typechecking follow-up

All 350 Mathlib 4.20 harness-projection checks completed: 290 passed, 60 failed, zero timeouts. Native results below check full exported contracts and, separately, pinned upstream contracts. For VERINA this includes both preconditions and postconditions, their auxiliaries and required source types. Implementations and correctness proofs are excluded.

## Mathlib 4.20 compatibility projection

| Source | Passed | Failed | Unresolved |
|---|---:|---:|---:|
| amitayusht/clever | 145 | 16 | 0 |
| sunblaze-ucb/verina | 145 | 44 | 0 |

These compatibility failures must not all be counted as defective references. The 16 CLEVER failures include 15 rows needing AllImports helpers and one needing the source-local `check_derivative` definition. VERINA's projection can mistake auxiliary definitions for the target predicate and does not certify the full pre/post pair. See [compatibility_failures.json](compatibility_failures.json) for diagnostics.

## Pinned native full contracts

| Source | Lean | Contract | Passed | Failed | Unresolved |
|---|---|---|---:|---:|---:|
| amitayusht/clever | 4.24.0 | exported | 157 | 4 | 0 |
| amitayusht/clever | 4.24.0 | upstream | 161 | 0 | 0 |
| sunblaze-ucb/verina | 4.18.0 | exported | 189 | 0 | 0 |
| sunblaze-ucb/verina | 4.18.0 | upstream | 189 | 0 | 0 |

Native typechecking is complete.

A pass establishes elaboration/typechecking in the recorded context, not correctness of the contract. Native context can contain helpers unavailable to agents; public-context eligibility remains a separate gate. Imports are moved to the file header and duplicate imports are removed when embedding exported auxiliary blocks; predicate bodies are preserved. The assembler checks that splitting the exported pre/aux/post representation loses no text.

VERINA uses its declared source imports, without adding a blanket Mathlib import. Source helpers already present verbatim (ignoring comments/whitespace) in an export are supplied only once. Row 237's suspected Int/Option type error was disproved: native elaboration inserts `some` on the integer side of the equality. Its separate complexity-contract concern remains.

CLEVER exports 104, 116, 143 and 146 are rejected in the pinned 4.24 environment because they use `List.indexOf`. Their pinned upstream counterparts use `List.idxOf` and pass. This is a version/export compatibility finding, not a claim that those exports fail in every Lean version. The references were not repaired.

The native context for VERINA rows 228 and 248 includes eight upstream Float axioms each. These are preserved and are not validated by an elaboration pass. Row results list local axiom declarations and admission tokens separately from diagnostics; this lexical inventory does not audit transitive library axioms.

## Native failures

### Row 104: def by_length(arr: List[int]) -> List[string] (exported_contract)

[Checked artifact](native_sources/exported_contract/row_104.lean)

```text
Unknown constant `List.indexOf`
```

### Row 116: def select_words(s : str, n : int) -> list[str] (exported_contract)

[Checked artifact](native_sources/exported_contract/row_116.lean)

```text
Invalid field `indexOf`: The environment does not contain `List.indexOf`
  words
has type
  List String
```

### Row 143: def order_by_points(nums: List[int]) -> List[int] (exported_contract)

[Checked artifact](native_sources/exported_contract/row_143.lean)

```text
Invalid field `indexOf`: The environment does not contain `List.indexOf`
  nums
has type
  List ℤ

Invalid field `indexOf`: The environment does not contain `List.indexOf`
  nums
has type
  List ℤ
```

### Row 146: def bf(planet1: str, planet2: str) -> List[str] (exported_contract)

[Checked artifact](native_sources/exported_contract/row_146.lean)

```text
Invalid field `indexOf`: The environment does not contain `List.indexOf`
  planets
has type
  List String

Invalid field `indexOf`: The environment does not contain `List.indexOf`
  planets
has type
  List String

Invalid field `indexOf`: The environment does not contain `List.indexOf`
  planets
has type
  List String

Invalid field `indexOf`: The environment does not contain `List.indexOf`
  planets
has type
  List String

Invalid field `indexOf`: The environment does not contain `List.indexOf`
  planets
has type
  List String

Invalid field `indexOf`: The environment does not contain `List.indexOf`
  planets
has type
  List String
```

## Reproduce

```powershell
.venv/Scripts/python.exe -X utf8 scripts/prepare_native_audit.py verina
.venv/Scripts/python.exe -X utf8 scripts/prepare_native_audit.py clever
.venv/Scripts/python.exe -X utf8 scripts/check_native_references.py verina
.venv/Scripts/python.exe -X utf8 scripts/check_native_references.py clever
.venv/Scripts/python.exe -X utf8 scripts/audit_lean_specgen_core.py
```

Provisioning needs network access and disk space. It creates isolated projects under `.external-tools/audit-native`; upstream checkouts remain the audit inputs. `native_environment_*.json` records versions, lockfile hashes and verified dependency commits; `native_results_*.jsonl` records per-artifact hashes, commands, diagnostics and timings. Results are checkpointed and reused only when artifact and environment fingerprints match.
