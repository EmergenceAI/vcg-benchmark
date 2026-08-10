# LeanAide Code-Spec Failure: Search-Insert Position (`verina_advanced_69`)

## Case summary

- Dataset: `sunblaze-ucb/verina`
- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_69:182`
- LeanAide upstream result: `failure`; all four candidates had command/elaboration errors
- LeanAide adapter result: recovered one rejected candidate
- Recorded comparison typecheck: LeanAide failed; `claude_vertex` passed
- Central issue: LeanAide omitted the sorted/distinct input assumption and recovered a candidate that relied on the deprecated, environment-sensitive `List.indexOf?` name.

## 1. Prompts

### Benchmark wrapper prompt

```text
Formalize the following behavioral program specification using Mathlib-valid Lean 4 syntax. Treat the described function as an opaque function argument named `impl`; do not implement it. State a proposition relating `impl`, its inputs, and its returned result, including the behavior described in the documentation. Translate source-language `float` values to `Rat`, integers to `Int` unless the documentation requires naturals, booleans to `Bool`, tuples to products, and optional values to `Option`. Prefer total list operations; when indexed access is necessary, use the guarded optional lookup syntax `xs[i]?`. Do not use `List.get?`, `List.get!`, or an unproved `xs[i]`. Write absolute values as `abs (x)` rather than vertical-bar notation. Return exactly one definition named `problem_spec`, with explicit binders for `impl` and the described inputs and with result type `Prop`. Its body must express the behavioral specification. Do not return a theorem, a proof, an implementation of `impl`, imports, commentary, or a Markdown code fence.

Program description:
-----Description-----
Given a sorted list of distinct integers and a target value, return the index if the target is found. If it is not found, return the index where it would be inserted to maintain the sorted order.

This function must preserve the sorted property of the list. The list is assumed to be strictly increasing and contain no duplicates.

-----Input-----
xs : List Int — a sorted list of distinct integers in increasing order
target : Int — the integer to search for

-----Output-----
A natural number (Nat) representing the index at which the target is found, or the index at which it should be inserted to maintain sorted order.
```

### Prompt added by upstream LeanAide

The upstream system/head instruction was:

```text
You are a coding assistant who translates from natural language to Lean Theorem Prover code following examples. The translated code is preceded by `import Mathlib._`, so do not include import statements. Suppress proofs for brevity.
```

LeanAide placed retrieved natural-language/Lean example pairs before:

```text
Translate the following statement into Lean 4:
## Definition: [the complete wrapper prompt above]

Give ONLY the Lean code
```

Its default retrieval configuration asks for 20 docstring-similar examples, two concise-description examples, and two full-description examples. The run retained neither their identities nor their text, so the dynamic example block cannot be reconstructed exactly.

## 2. Input and ground-truth target

The input requires the ordinary lower-bound/search-insert position for a strictly increasing, duplicate-free list.

The stored target fragment is:

```lean
List.Pairwise (· < ·) xs

let allBeforeLess := (List.range result).all (fun i => xs[i]! < target)
let inBounds := result ≤ xs.length
let insertedCorrectly :=
  result < xs.length → target ≤ xs[result]!
inBounds ∧ allBeforeLess ∧ insertedCorrectly
```

The fragment appears to have lost connective/context text during source extraction. Read naturally, `List.Pairwise (· < ·) xs` is the sortedness precondition, followed by the result obligations: the result is in bounds, every earlier element is smaller, and the element at the result—if present—is at least the target.

## 3. Raw LeanAide output

LeanAide returned four candidates, all rejected. Shown without JSON transport fields:

### Candidate 1 — free variable

```lean
def problem_spec (impl : List Int → Int → Nat) (xs : List Int) (target : Int) : Prop :=
  let result := impl xs target
  (∀ i : Nat, i < xs.length → xs[i]? = some target → result = i) ∧
  (∀ i : Nat, i < xs.length → xs[i]? = some target → True) ∧
  ((∀ i : Nat, xs[i]? ≠ some target) →
    result ≤ xs.length ∧
    (∀ i : Nat, i < result → xs[i]? = some v → v < target) ∧
    (∀ i : Nat, result ≤ i → i < xs.length → xs[i]? = some v → target < v)) ∧
  (xs.length = 0 → result = 0 ∨ result = 0)
```

Upstream diagnostic: `v` is unbound. The final empty-list disjunction is also a duplicated tautology.

### Candidates 2 and 3 — invalid proof obligations

Both used terms such as:

```lean
xs.get ⟨i, by omega⟩
```

under hypotheses that did not establish `i < xs.length`. LeanAide reported that `omega` could not prove the bound.

### Candidate 4 — unavailable/deprecated API

```lean
def problem_spec (impl : List Int → Int → Nat) (xs : List Int) (target : Int) : Prop :=
  let result := impl xs target
  (∀ i : Nat, xs[i]? = some target → result = i) ∧
  (xs.indexOf? target = none →
    result ≤ xs.length ∧
    (∀ i : Nat, i < result → ∃ v : Int, xs[i]? = some v ∧ v < target) ∧
    (∀ i : Nat, result ≤ i → i < xs.length →
      ∃ v : Int, xs[i]? = some v ∧ target < v))
```

Upstream diagnostic: `List.indexOf?` was unavailable in that elaboration environment.

## 4. Post-processed LeanAide output

The adapter recovered candidate 4 and returned it unchanged:

```lean
def problem_spec (impl : List Int → Int → Nat) (xs : List Int) (target : Int) : Prop :=
  let result := impl xs target
  (∀ i : Nat, xs[i]? = some target → result = i) ∧
  (xs.indexOf? target = none →
    result ≤ xs.length ∧
    (∀ i : Nat, i < result → ∃ v : Int, xs[i]? = some v ∧ v < target) ∧
    (∀ i : Nat, result ≤ i → i < xs.length →
      ∃ v : Int, xs[i]? = some v ∧ target < v))
```

The adapter's validation environment accepted it with a warning that `List.indexOf?` is deprecated in favor of `List.idxOf?`; the later comparison recorded the prediction as a typecheck failure. The disagreement between LeanAide's environment, recovery validation, and final metric environment is itself a reliability problem.

## 5. Vanilla prompted Claude output

```lean
def problem_spec (impl : List Int → Int → Nat) (xs : List Int) (target : Int) : Prop :=
  let result := impl xs target
  (∀ i j, i < j → j < xs.length → xs[i]! < xs[j]!) →
  result ≤ xs.length ∧
  ((∃ i, i < xs.length ∧ xs[i]! = target) →
    result < xs.length ∧ xs[result]! = target) ∧
  ((∀ i, i < xs.length → xs[i]! ≠ target) →
    (∀ i, i < result → xs[i]! < target) ∧
    (∀ i, result ≤ i → i < xs.length → target < xs[i]!))
```

The raw Claude response wrapped this declaration in a Markdown fence; the benchmark's extraction/typecheck path accepted the Lean artifact.

## 6. Why LeanAide likely did poorly

The example needs two ideas to be composed cleanly: a global `List.Pairwise (· < ·)` precondition and a lower-bound characterization of the returned index. LeanAide's candidates instead concentrated on safe indexing mechanics. Two candidates attempted dependent `List.get` calls with automatically proved bounds, one introduced unbound witnesses, and the last reached for an API name that differed across environments. This pattern suggests that retrieved examples helped with local list lookup syntax but did not provide a close search-insert/lower-bound contract.

More importantly, every LeanAide candidate dropped the sortedness assumption. Candidate 4 therefore constrains `impl` on arbitrary unsorted inputs, where “the insertion position” is not well-defined. Claude explicitly makes strict sortedness an antecedent.

Candidate 4 also tests absence with `indexOf?` before stating insertion-point properties. That dependency is unnecessary: the target's lower-bound characterization works uniformly whether the target is present or absent. Using it made the spec more version-sensitive without improving its meaning.

Finally, the pipeline selected a candidate LeanAide itself had rejected. Recovery happened because different environments disagreed about the API name. A robust post-processor should not turn an upstream failure into an apparently usable artifact without recording and reconciling that environment mismatch.

## 7. Contrast

| Aspect | LeanAide | `claude_vertex` |
|---|---|---|
| Upstream generation | Four rejected candidates | One coherent candidate |
| Sortedness assumption | Missing | Explicit strict-sortedness antecedent |
| Found-target behavior | Forces the result to every matching index | States that the returned in-bounds element equals the target |
| Absent-target behavior | Uses deprecated `indexOf?`, then partitions around `result` | Directly partitions elements before/after `result` |
| Environment robustness | Different stages disagree about `indexOf?` | Recorded typecheck passed |
| Fit to target | Misses its apparent `List.Pairwise` precondition | Closely matches the lower-bound interpretation |

Claude's output is clearer and more stable for this input. LeanAide's retrieval/elaboration loop produced several locally plausible list expressions but failed to preserve the central domain assumption or converge on an environment-portable declaration.
