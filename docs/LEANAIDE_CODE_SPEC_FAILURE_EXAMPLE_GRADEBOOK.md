# LeanAide Code-Spec Failure: Grade Book (`LF2650`)

This case complements the checkered-board case study with a simpler arithmetic failure. LeanAide generated a plausible-looking grade relation, but it did not elaborate and omitted explicit input constraints. The one-pass `claude_vertex` baseline elaborated successfully.

## Case summary

- Dataset: `beneficial-ai-foundation/vericoding`
- Source ID: `LF2650`
- Benchmark task ID: `specgen:lean:beneficial-ai-foundation/vericoding:LF2650:3610`
- LeanAide typecheck: failed (`unknown identifier 'Rat'`)
- `claude_vertex` typecheck: passed
- Semantic metrics: neither artifact was judged equivalent to the reference; Claude's advantage here is syntactic validity and better constraint coverage, not proven semantic equivalence.

## 1. Prompts

### 1.1 Benchmark wrapper prompt sent to LeanAide

The benchmark's `translate_def` adapter supplied the following `definition_text`:

```text
Formalize the following behavioral program specification using Mathlib-valid Lean 4 syntax. Treat the described function as an opaque function argument named `impl`; do not implement it. State a proposition relating `impl`, its inputs, and its returned result, including the behavior described in the documentation. Translate source-language `float` values to `Rat`, integers to `Int` unless the documentation requires naturals, booleans to `Bool`, tuples to products, and optional values to `Option`. Prefer total list operations; when indexed access is necessary, use the guarded optional lookup syntax `xs[i]?`. Do not use `List.get?`, `List.get!`, or an unproved `xs[i]`. Write absolute values as `abs (x)` rather than vertical-bar notation. Return exactly one definition named `problem_spec`, with explicit binders for `impl` and the described inputs and with result type `Prop`. Its body must express the behavioral specification. Do not return a theorem, a proof, an implementation of `impl`, imports, commentary, or a Markdown code fence.

Program description:
/-
## Grade book

Complete the function so that it finds the mean of the three scores passed to it and returns the letter value associated with that grade.

Numerical Score    | Letter Grade
---                | ---
90 <= score <= 100 | 'A'
80 <= score < 90   | 'B'
70 <= score < 80   | 'C'
60 <= score < 70   | 'D'
 0 <= score < 60   | 'F'

Tested values are all between 0 and 100. Theres is no need to check for negative values or values greater than 100.
-/
```

### 1.2 Prompt supplied by upstream LeanAide

LeanAide's default message-builder instruction is:

```text
You are a coding assistant who translates from natural language to Lean Theorem Prover code following examples. The translated code is preceded by `import Mathlib._`, so do not include import statements. Suppress proofs for brevity.
```

It places retrieved natural-language/Lean examples before this final user request:

```text
The following are some examples of statements and their translations (proofs are suppressed for brevity):

[retrieved natural-language/Lean example pairs]

Translate the following statement into Lean 4:
## Definition: [the complete wrapper prompt above]

Give ONLY the Lean code
```

The default retriever requests 20 docstring-similar examples, two concise-description examples, and two full-description examples. As in the first case study, the run did not retain the identities or contents of those retrieved examples, so that dynamic portion of the exact prompt is unrecoverable.

## 2. Input and ground-truth target

### Input

The input asks for the mean of three scores and the usual `A`–`F` interval mapping. All tested scores are in `[0, 100]`. The wording does not explicitly settle whether “mean” should use exact rational division or source-language integer division.

### Ground-truth target

```lean
theorem get_grade_valid_output (s1 s2 s3 : Int)
    (h1 : 0 ≤ s1 ∧ s1 ≤ 100)
    (h2 : 0 ≤ s2 ∧ s2 ≤ 100)
    (h3 : 0 ≤ s3 ∧ s3 ≤ 100) :
  let grade := get_grade s1 s2 s3
  grade = 'A' ∨ grade = 'B' ∨ grade = 'C' ∨ grade = 'D' ∨ grade = 'F'

theorem get_grade_A (s1 s2 s3 : Int)
    (h1 : 0 ≤ s1 ∧ s1 ≤ 100)
    (h2 : 0 ≤ s2 ∧ s2 ≤ 100)
    (h3 : 0 ≤ s3 ∧ s3 ≤ 100)
    (avg : (s1 + s2 + s3) / 3 ≥ 90) :
  get_grade s1 s2 s3 = 'A'

theorem get_grade_B (s1 s2 s3 : Int)
    (h1 : 0 ≤ s1 ∧ s1 ≤ 100)
    (h2 : 0 ≤ s2 ∧ s2 ≤ 100)
    (h3 : 0 ≤ s3 ∧ s3 ≤ 100)
    (avg : (s1 + s2 + s3) / 3 ≥ 80 ∧ (s1 + s2 + s3) / 3 < 90) :
  get_grade s1 s2 s3 = 'B'

theorem get_grade_C (s1 s2 s3 : Int)
    (h1 : 0 ≤ s1 ∧ s1 ≤ 100)
    (h2 : 0 ≤ s2 ∧ s2 ≤ 100)
    (h3 : 0 ≤ s3 ∧ s3 ≤ 100)
    (avg : (s1 + s2 + s3) / 3 ≥ 70 ∧ (s1 + s2 + s3) / 3 < 80) :
  get_grade s1 s2 s3 = 'C'

theorem get_grade_D (s1 s2 s3 : Int)
    (h1 : 0 ≤ s1 ∧ s1 ≤ 100)
    (h2 : 0 ≤ s2 ∧ s2 ≤ 100)
    (h3 : 0 ≤ s3 ∧ s3 ≤ 100)
    (avg : (s1 + s2 + s3) / 3 ≥ 60 ∧ (s1 + s2 + s3) / 3 < 70) :
  get_grade s1 s2 s3 = 'D'

theorem get_grade_F (s1 s2 s3 : Int)
    (h1 : 0 ≤ s1 ∧ s1 ≤ 100)
    (h2 : 0 ≤ s2 ∧ s2 ≤ 100)
    (h3 : 0 ≤ s3 ∧ s3 ≤ 100)
    (avg : (s1 + s2 + s3) / 3 < 60) :
  get_grade s1 s2 s3 = 'F'
```

The reference uses `Int` division and explicitly carries the three `[0, 100]` preconditions.

## 3. Raw LeanAide output

The comparison retained the candidate-level prediction but not the surrounding LeanAide transport response. The raw Lean candidate available for analysis is:

```lean
def problem_spec (impl : Int → Int → Int → Char) (s1 s2 s3 : Int) : Prop :=
  let mean : Rat := (s1 + s2 + s3 : Int) / 3
  (90 ≤ mean → impl s1 s2 s3 = 'A') ∧
    (80 ≤ mean ∧ mean < 90 → impl s1 s2 s3 = 'B') ∧
      (70 ≤ mean ∧ mean < 80 → impl s1 s2 s3 = 'C') ∧
        (60 ≤ mean ∧ mean < 70 → impl s1 s2 s3 = 'D') ∧
          (0 ≤ mean ∧ mean < 60 → impl s1 s2 s3 = 'F')
```

Unlike the first case, the archive does not permit distinguishing provider formatting from adapter formatting. It would be inaccurate to invent a fuller raw response.

## 4. Post-processed LeanAide output

The adapter returned the same declaration as the benchmark prediction:

```lean
def problem_spec (impl : Int → Int → Int → Char) (s1 s2 s3 : Int) : Prop :=
  let mean : Rat := (s1 + s2 + s3 : Int) / 3
  (90 ≤ mean → impl s1 s2 s3 = 'A') ∧
    (80 ≤ mean ∧ mean < 90 → impl s1 s2 s3 = 'B') ∧
      (70 ≤ mean ∧ mean < 80 → impl s1 s2 s3 = 'C') ∧
        (60 ≤ mean ∧ mean < 70 → impl s1 s2 s3 = 'D') ∧
          (0 ≤ mean ∧ mean < 60 → impl s1 s2 s3 = 'F')
```

The benchmark's minimal validation environment rejected line 2 with `unknown identifier 'Rat'`.

## 5. Vanilla prompted Claude (`claude_vertex`) output

```lean
def problem_spec (impl : Nat → Nat → Nat → Char) (s1 s2 s3 : Nat) : Prop :=
  let mean := (s1 + s2 + s3) / 3
  s1 ≤ 100 → s2 ≤ 100 → s3 ≤ 100 →
  (90 ≤ mean → impl s1 s2 s3 = 'A') ∧
  (80 ≤ mean ∧ mean < 90 → impl s1 s2 s3 = 'B') ∧
  (70 ≤ mean ∧ mean < 80 → impl s1 s2 s3 = 'C') ∧
  (60 ≤ mean ∧ mean < 70 → impl s1 s2 s3 = 'D') ∧
  (mean < 60 → impl s1 s2 s3 = 'F')
```

This artifact typechecked. Its use of `Nat` makes non-negativity intrinsic and its three implications preserve the upper bounds. It also uses natural-number division, whereas the target uses integer division. For the stated nonnegative score domain these divisions have the same flooring behavior.

## 6. Why LeanAide likely did poorly here

The most direct cause is a prompt/environment mismatch. The wrapper explicitly says to translate source-language integers to `Int`, and mentions `Rat` as the representation of source-language floats. LeanAide chose `Int` inputs but promoted the mean to `Rat`, presumably interpreting the English word “mean” as exact rational division. Yet the upstream system prompt says the completion is preceded by `import Mathlib._`, while the benchmark validates the recovered declaration in a minimal standalone file without imports. In that environment the short name `Rat` is unavailable. Claude avoided this dependency by choosing core `Nat` arithmetic.

This is especially revealing because retrieval should ordinarily be one of LeanAide's strengths on a textbook interval-classification problem. The generated chain of implications is structurally sensible, suggesting that examples helped with the broad theorem shape. They did not resolve the representation boundary between `Int`, `Rat`, imported Mathlib names, and the benchmark's import-free artifact contract.

LeanAide also dropped all three `[0, 100]` preconditions. They are not cosmetic: without them, negative inputs fall outside every antecedent and make the specification vacuous, while means above 100 still trigger the `A` clause. The target repeats the bounds on every theorem. Claude models the inputs as `Nat` and explicitly retains each upper bound.

Finally, LeanAide silently changes the target's arithmetic. The reference computes `(s1 + s2 + s3) / 3` in `Int`; LeanAide annotates `mean : Rat`, seeking exact division. For scores such as `(89, 90, 90)`, exact mean and integer-floor mean differ. Although both remain below 90 in this example, the type change is still an unjustified semantic departure from the reference and source implementation conventions.

## 7. LeanAide versus `claude_vertex`

| Aspect | LeanAide | `claude_vertex` |
|---|---|---|
| Typecheck | Failed: `Rat` unavailable in the validation environment | Passed |
| Input types | `Int` | `Nat` |
| Mean | Attempts rational mean | Uses natural-number floor division |
| Score bounds | Omits all bounds | Non-negativity intrinsic; explicitly requires each score `≤ 100` |
| Grade intervals | Captures all five intervals | Captures all five intervals |
| Match to reference arithmetic | Changes `Int` division to `Rat` division | Uses `Nat` rather than `Int`, but agrees on nonnegative floor division |
| Dependency robustness | Relies on an import-sensitive `Rat` name | Uses core types and operations |
| Semantic-equivalence result | Not established; LeanScorer failed it | Not established; BEq/LeanScorer failed it despite typechecking |

Claude's output is not a perfect reconstruction of the target, but it is a substantially better benchmark artifact: it elaborates, preserves the valid-input constraints, and avoids relying on an import that the returned source does not contain. LeanAide's failure is specifically the interaction of an exact-mean interpretation, its Mathlib-oriented upstream prompt, the wrapper's import prohibition, and the benchmark's minimal validation environment.
