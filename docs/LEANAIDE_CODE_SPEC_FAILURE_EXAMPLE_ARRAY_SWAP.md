# LeanAide Code-Spec Failure: Swap Array Elements (`verina_basic_95`)

## Case summary

- Dataset: `sunblaze-ucb/verina`
- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_95:165`
- LeanAide provider result: `success`
- Recorded comparison typecheck: LeanAide failed; `claude_vertex` passed
- Central semantic failure: LeanAide omitted `i ≥ 0` and `j ≥ 0` before applying `Int.toNat`, so negative indices can silently alias index zero.

## 1. Prompts

### Benchmark wrapper prompt

```text
Formalize the following behavioral program specification using Mathlib-valid Lean 4 syntax. Treat the described function as an opaque function argument named `impl`; do not implement it. State a proposition relating `impl`, its inputs, and its returned result, including the behavior described in the documentation. Translate source-language `float` values to `Rat`, integers to `Int` unless the documentation requires naturals, booleans to `Bool`, tuples to products, and optional values to `Option`. Prefer total list operations; when indexed access is necessary, use the guarded optional lookup syntax `xs[i]?`. Do not use `List.get?`, `List.get!`, or an unproved `xs[i]`. Write absolute values as `abs (x)` rather than vertical-bar notation. Return exactly one definition named `problem_spec`, with explicit binders for `impl` and the described inputs and with result type `Prop`. Its body must express the behavioral specification. Do not return a theorem, a proof, an implementation of `impl`, imports, commentary, or a Markdown code fence.

Program description:
-----Description-----  
This problem involves swapping two elements in an array of integers at specified positions. Given an array and two indices, the task is to exchange these elements so that the element from the first index moves to the second index and vice versa, while all other elements remain unchanged.

-----Input-----  
The input consists of:  
• arr: An array of integers.  
• i: An integer representing the first index (0-indexed) whose element is to be swapped.  
• j: An integer representing the second index (0-indexed) whose element is to be swapped.

-----Output-----  
The output is an array of integers which:  
• Has the same size as the input array.  
• Contains the element originally at index i in position j and the element originally at index j in position i.  
• Leaves all other elements unchanged.

-----Note-----  
It is assumed that both indices i and j are non-negative and within the bounds of the array (i.e., Int.toNat i and Int.toNat j are less than arr.size).
```

### Prompt added by upstream LeanAide

```text
You are a coding assistant who translates from natural language to Lean Theorem Prover code following examples. The translated code is preceded by `import Mathlib._`, so do not include import statements. Suppress proofs for brevity.
```

After its retrieved examples, LeanAide supplied:

```text
Translate the following statement into Lean 4:
## Definition: [the complete wrapper prompt above]

Give ONLY the Lean code
```

The run did not preserve the dynamic retrieved-example block. The configured retrieval was 20 docstring examples plus two concise-description and two full-description examples.

## 2. Input and ground-truth target

The source asks for an array element swap at two valid non-negative integer indices.

The stored target fragment is:

```lean
i ≥ 0 ∧
j ≥ 0 ∧
Int.toNat i < arr.size ∧
Int.toNat j < arr.size

(result[Int.toNat i]! = arr[Int.toNat j]!) ∧
(result[Int.toNat j]! = arr[Int.toNat i]!) ∧
(∀ (k : Nat), k < arr.size →
  k ≠ Int.toNat i → k ≠ Int.toNat j →
  result[k]! = arr[k]!)
```

As with some Verina rows, connective/context text appears to have been lost between the precondition and postcondition fragments. The non-negativity requirements are nevertheless explicit and material.

## 3. Raw LeanAide output

LeanAide returned this `definition_code`:

```lean
def problem_spec
    (impl : List Int → Int → Int → List Int)
    (arr : List Int) (i : Int) (j : Int) : Prop :=
  let result := impl arr i j
  let ni := Int.toNat i
  let nj := Int.toNat j
  ni < arr.length ∧ nj < arr.length →
    result.length = arr.length ∧
      result[nj]? = arr[ni]? ∧
        result[ni]? = arr[nj]? ∧
          ∀ k : Nat, k < arr.length →
            k ≠ ni → k ≠ nj → result[k]? = arr[k]?
```

The provider labeled the response a success.

## 4. Post-processed LeanAide output

Post-processing returned the same declaration; no semantic repair was applied:

```lean
def problem_spec
    (impl : List Int → Int → Int → List Int)
    (arr : List Int) (i : Int) (j : Int) : Prop :=
  let result := impl arr i j
  let ni := Int.toNat i
  let nj := Int.toNat j
  ni < arr.length ∧ nj < arr.length →
    result.length = arr.length ∧
      result[nj]? = arr[ni]? ∧
        result[ni]? = arr[nj]? ∧
          ∀ k : Nat, k < arr.length →
            k ≠ ni → k ≠ nj → result[k]? = arr[k]?
```

The comparison run recorded this prediction as failing typecheck, even though the adapter's immediate recovery validator reported a clean elaboration. This is another cross-stage validation discrepancy.

## 5. Vanilla prompted Claude output

```lean
def problem_spec
    (impl : Array Int → Int → Int → Array Int)
    (arr : Array Int) (i : Int) (j : Int) : Prop :=
  let i_nat := i.toNat
  let j_nat := j.toNat
  0 ≤ i ∧ i_nat < arr.size ∧
  0 ≤ j ∧ j_nat < arr.size ∧
  let result := impl arr i j
  result.size = arr.size ∧
  result[j_nat]? = arr[i_nat]? ∧
  result[i_nat]? = arr[j_nat]? ∧
  (∀ k : Nat, k < arr.size →
    k ≠ i_nat → k ≠ j_nat → result[k]? = arr[k]?)
```

Claude's raw provider response used a Markdown fence. The extracted artifact passed the recorded typecheck.

## 6. Why LeanAide likely did poorly

The failure is specific and consequential: `Int.toNat` maps every negative integer to `0`. LeanAide checks only the converted values:

```lean
ni < arr.length ∧ nj < arr.length
```

For a nonempty list, `i = -1` therefore passes the `ni` bound as index zero. The spec then requires `impl arr (-1) j` to behave as if `i` were zero, despite the input and target explicitly restricting indices to non-negative values. Claude retains `0 ≤ i` and `0 ≤ j` before the bounds.

This likely reflects retrieval overfitting to ordinary natural-indexed list-swap examples. The generated structural postcondition is otherwise good: same length, exchanged positions, all other positions unchanged. The unusual part of this task is that the external interface uses `Int` indices and requires a proof-relevant conversion boundary. LeanAide preserved the conversion but lost the condition that makes it faithful.

LeanAide also translated the stated array to `List Int`, while Claude used `Array Int` and therefore stayed closer to both the source vocabulary and target's `.size`. Lists can express the same contract, so this is not intrinsically wrong, but it increases distance from the reference and may contribute to metric/typecheck instability.

Finally, the wrapper says to state behavior over opaque `impl`, which both systems do. This case is therefore not a definition-versus-specification confusion. It isolates a narrower weakness: a critical precondition was dropped even though it was repeated in both the prose note and ground truth.

## 7. Contrast

| Aspect | LeanAide | `claude_vertex` |
|---|---|---|
| Container model | `List Int` | `Array Int` |
| Non-negative indices | Omitted | Explicitly requires `0 ≤ i` and `0 ≤ j` |
| Bounds | Checks only converted `Nat` indices | Checks non-negativity and converted bounds |
| Negative-index behavior | Incorrectly aliases negatives to index zero | Excluded by the precondition |
| Same-size guarantee | Explicit | Explicit |
| Swapped positions | Explicit | Explicit |
| Other positions unchanged | Explicit | Explicit |
| Recorded typecheck | Failed, despite immediate validator success | Passed |
| Match to target | Misses two explicit preconditions and changes `Array` to `List` | Closely follows the target fragment |

The outputs are superficially similar, which makes this a useful pathology. LeanAide captured nearly every postcondition but omitted exactly the assumptions required to make `Int.toNat` sound as an index translation. Claude's version is both closer to the target and robust on the negative-index boundary.
