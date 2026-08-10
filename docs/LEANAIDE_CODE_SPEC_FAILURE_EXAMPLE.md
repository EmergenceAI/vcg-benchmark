# LeanAide Code-Spec Failure: Checkered Board (`LF3626`)

This document records one concrete failure from the Lean SpecGen comparison. It presents the artifacts as prompts and Lean source rather than as the JSON envelopes stored by the benchmark.

## Case summary

- Dataset: `beneficial-ai-foundation/vericoding`
- Source ID: `LF3626`
- Benchmark task ID: `specgen:lean:beneficial-ai-foundation/vericoding:LF3626:742`
- LeanAide result: did not typecheck
- Vanilla prompted Claude-on-Vertex result: typechecked
- Important qualification: the reference spec is internally inconsistent about which glyph should occupy the upper-left square. This is discussed below. Claude follows the prose and examples; one part of the reference theorem does not.

## 1. Prompts sent through the LeanAide pipeline

There are two prompt layers. The benchmark wrapper constructs `definition_text`; LeanAide then embeds that text in its own retrieval-augmented translation prompt.

### 1.1 Benchmark wrapper prompt

The wrapper sent the following text as the `definition_text` of a `translate_def` request (with `fallback = false`):

```text
Formalize the following behavioral program specification using Mathlib-valid Lean 4 syntax. Treat the described function as an opaque function argument named `impl`; do not implement it. State a proposition relating `impl`, its inputs, and its returned result, including the behavior described in the documentation. Translate source-language `float` values to `Rat`, integers to `Int` unless the documentation requires naturals, booleans to `Bool`, tuples to products, and optional values to `Option`. Prefer total list operations; when indexed access is necessary, use the guarded optional lookup syntax `xs[i]?`. Do not use `List.get?`, `List.get!`, or an unproved `xs[i]`. Write absolute values as `abs (x)` rather than vertical-bar notation. Return exactly one definition named `problem_spec`, with explicit binders for `impl` and the described inputs and with result type `Prop`. Its body must express the behavioral specification. Do not return a theorem, a proof, an implementation of `impl`, imports, commentary, or a Markdown code fence.

Program description:
/-
Write a function which takes one parameter representing the dimensions of a checkered board. The board will always be square, so 5 means you will need a 5x5 board.

The dark squares will be represented by a unicode white square, while the light squares will be represented by a unicode black square (the opposite colours ensure the board doesn't look reversed on code wars' dark background). It should return a string of the board with a space in between each square and taking into account new lines.

An even number should return a board that begins with a dark square. An odd number should return a board that begins with a light square.

The input is expected to be a whole number that's at least two, and returns false otherwise (Nothing in Haskell).

Examples:

checkered_board(5)

returns the string

■ □ ■ □ ■
□ ■ □ ■ □
■ □ ■ □ ■
□ ■ □ ■ □
■ □ ■ □ ■

There should be no trailing white space at the end of each line, or new line characters at the end of the string.
... language-specific Unicode notes omitted here; they do not change the specification ...
-/
```

The ellipsis above only abbreviates Ruby/HTML-entity advice from the dataset input. The behavioral clauses and example are reproduced verbatim.

### 1.2 Prompt added by upstream LeanAide

LeanAide's default message builder supplies this system/head instruction:

```text
You are a coding assistant who translates from natural language to Lean Theorem Prover code following examples. The translated code is preceded by `import Mathlib._`, so do not include import statements. Suppress proofs for brevity.
```

It retrieves examples similar to the complete wrapper text, turns each into a natural-language/Lean dialogue, and then supplies the current request in this form:

```text
The following are some examples of statements and their translations (proofs are suppressed for brevity):

[retrieved natural-language/Lean example pairs]

Translate the following statement into Lean 4:
## Definition: [the complete benchmark wrapper prompt shown above]

Give ONLY the Lean code
```

The default retrieval configuration asks for 20 examples by docstring similarity, two by concise-description similarity, and two by full-description similarity. The run artifact preserves the wrapper request and generated candidates, but not the identities or text of the retrieved examples. Consequently the exact retrieved example block cannot be reconstructed from this run. This is itself a provenance limitation: the influential part of LeanAide's prompt is not recorded alongside the generation.

## 2. Input and ground-truth target

### Input

The material requirements are:

- produce an `n × n` checkerboard string;
- separate cells with spaces and rows with newlines;
- use no trailing space or trailing newline;
- invalid input (`n < 2`) returns false/`Nothing`;
- “dark” is represented by the visually white glyph `□`, while “light” is represented by `■`;
- an even board begins with dark `□`; an odd board begins with light `■`.

The supplied `n = 5` example therefore begins with `■`.

### Ground-truth target spec

```lean
theorem valid_board_pattern (n : Int) (h : n ≥ 2) :
  let result := checkered_board n
  let rows := result.splitOn "\n"
  (result.isEmpty = false) ∧
  (rows.length = n) ∧
  (∀ row ∈ rows, (row.splitOn " ").length = n) ∧
  (∀ (i j : Nat), i < n.toNat → j < n.toNat →
    ((rows.get! i).splitOn " ").get! j =
      if ((i : Int) + j) % 2 = n % 2
      then "■"
      else "□")

/- For invalid inputs (n ≤ 1), checkered_board returns false -/

theorem invalid_inputs (n : Int) (h : n ≤ 1) :
  checkered_board n = "false"
```

The target's examples show odd boards beginning with `■` and the `n = 2` board beginning with `□`, which agrees with the input. Its displayed cell equation, however, has the glyphs reversed: at `(i, j) = (0, 0)`, it selects `■` for even `n` and `□` for odd `n`. Any semantic comparison should account for this defect in the reference rather than treating it as an unambiguous oracle.

## 3. Raw LeanAide generation

LeanAide produced the following candidate text. This is the human-readable candidate inside its failed/unparsed response, without the surrounding JSON transport object:

```lean
4
def problem_spec (impl : Int → Option String) (n : Int) : Prop :=
  let dark := "■"
  let light := "□"
  let square (row col : Int) : String :=
    if n % 2 == 0 then
      -- even: starts with dark
      if (row + col) % 2 == 0 then dark else light
    else
      -- odd: starts with light
      if (row + col) % 2 == 0 then light else dark
  let buildRow (row : Int) : String :=
    (List.range n.toNat).foldl (fun acc i =>
      let col := (i : Int)
      let sq := square row col
      if i == 0 then sq else acc ++ " " ++ sq) ""
  let buildBoard : String :=
    (List.range n.toNat).foldl (fun acc i =>
      let row := (i : Int)
      let r := buildRow row
      if i == 0 then r else acc ++ "\n" ++ r) ""
  if n < 2 then
    impl n = none
  else
    impl n = some buildBoard
```

## 4. Post-processed LeanAide output

The historical adapter marked this as an unparsed pass-through, so post-processing returned the same text, including the leading `4`:

```lean
4
def problem_spec (impl : Int → Option String) (n : Int) : Prop :=
  let dark := "■"
  let light := "□"
  let square (row col : Int) : String :=
    if n % 2 == 0 then
      -- even: starts with dark
      if (row + col) % 2 == 0 then dark else light
    else
      -- odd: starts with light
      if (row + col) % 2 == 0 then light else dark
  let buildRow (row : Int) : String :=
    (List.range n.toNat).foldl (fun acc i =>
      let col := (i : Int)
      let sq := square row col
      if i == 0 then sq else acc ++ " " ++ sq) ""
  let buildBoard : String :=
    (List.range n.toNat).foldl (fun acc i =>
      let row := (i : Int)
      let r := buildRow row
      if i == 0 then r else acc ++ "\n" ++ r) ""
  if n < 2 then
    impl n = none
  else
    impl n = some buildBoard
```

This is deliberately repeated verbatim: for this historical run, the extracted benchmark prediction and the raw candidate were identical.

## 5. Vanilla prompted Claude (`claude_vertex`) output

```lean
-- Unicode characters for the board squares
def darkSquare : String := "□"
def lightSquare : String := "■"

def cellChar (startsDark : Bool) (row col : Nat) : String :=
  let isDark := (row + col) % 2 == 0
  if startsDark then
    if isDark then darkSquare else lightSquare
  else
    if isDark then lightSquare else darkSquare

def boardRow (startsDark : Bool) (n row : Nat) : String :=
  let cells := List.range n |>.map (fun col => cellChar startsDark row col)
  String.intercalate " " cells

def boardString (n : Nat) : String :=
  let startsDark := n % 2 == 0
  let rows := List.range n |>.map (fun row => boardRow startsDark n row)
  String.intercalate "\n" rows

def noTrailingWhitespace (s : String) : Prop :=
  ∀ line ∈ s.splitOn "\n", ¬(line.endsWith " ")

def noTrailingNewline (s : String) : Prop :=
  ¬(s.endsWith "\n")

def problem_spec (impl : Nat → Option String) (n : Nat) : Prop :=
  (n < 2 → impl n = none) ∧
  (n ≥ 2 →
    ∃ board : String,
      impl n = some board ∧
      (board.splitOn "\n").length = n ∧
      (∀ line ∈ board.splitOn "\n",
        (line.splitOn " ").length = n) ∧
      noTrailingWhitespace board ∧
      noTrailingNewline board ∧
      (n % 2 = 0 → board.startsWith darkSquare) ∧
      (n % 2 = 1 → board.startsWith lightSquare) ∧
      (∀ row col : Nat, row < n → col + 1 < n →
        let lines := board.splitOn "\n"
        ∀ (hr : row < lines.length),
          let cells := (lines.get ⟨row, hr⟩).splitOn " "
          ∀ (hc : col < cells.length) (hc1 : col + 1 < cells.length),
            cells.get ⟨col, hc⟩ ≠ cells.get ⟨col + 1, hc1⟩) ∧
      (∀ row : Nat, row + 1 < n →
        let lines := board.splitOn "\n"
        ∀ (hr : row < lines.length) (hr1 : row + 1 < lines.length),
          let cells0 := (lines.get ⟨row, hr⟩).splitOn " "
          let cells1 := (lines.get ⟨row + 1, hr1⟩).splitOn " "
          ∀ (hc0 : 0 < cells0.length) (hc1 : 0 < cells1.length),
            cells0.get ⟨0, hc0⟩ ≠ cells1.get ⟨0, hc1⟩))
```

This artifact typechecked in the comparison run. Typechecking does not establish semantic equivalence, but here it also follows the input's deliberately counterintuitive glyph convention: dark is `□`, light is `■`.

## 6. Why LeanAide likely did poorly on this input

Several failure mechanisms are visible in this particular artifact.

First, the task is an executable string-layout contract, not a conventional mathematical theorem. LeanAide's upstream workflow retrieves Mathlib statements by semantic similarity and demonstrates natural-language-to-Lean translations. The useful operations here are `String.intercalate`, `String.splitOn`, `String.endsWith`, exact row/cell cardinalities, and a parity-indexed glyph relation. Generic retrieved Mathlib theorem statements are unlikely to demonstrate that combination. Because the run did not record the retrieved examples, poor retrieval fit cannot be proven after the fact, but the output's hand-built string program is consistent with a lack of a close specification example.

Second, the wrapper and upstream workflow pull in different directions. The wrapper explicitly asks for an opaque relational spec and forbids implementations or computational helpers. LeanAide's upstream request labels the whole wrapper text as a **Definition**, asks for “ONLY the Lean code,” and is designed to translate definitions. The result follows the upstream definition-generation bias: it constructs `square`, `buildRow`, and `buildBoard` inside the proposition. It therefore specifies one particular implementation rather than stating observable board properties. Even without the parse error, this is a poor Code Spec for comparing alternative implementations.

Third, the input contains a deliberately surprising naming convention: the “dark” square is the white glyph `□`, and the “light” square is the black glyph `■`. LeanAide normalizes the names back to their visual appearance (`dark := "■"`, `light := "□"`) and consequently reverses the explicitly stated behavior. Claude preserves the task's semantic names despite the visual mismatch.

Fourth, the leading `4` makes the candidate invalid Lean before elaboration begins. It may be residue from a malformed completion or extraction boundary. LeanAide returned the candidate as unparsed, and the old benchmark adapter passed it through rather than isolating the declaration. This is a pipeline failure in addition to the semantic failure.

Finally, the candidate never states the important negative layout properties independently: no trailing whitespace and no trailing newline. Its constructed `buildBoard` happens to avoid them, but this is an implementation fact, not an explicit contract that can be checked against an arbitrary opaque `impl`.

## 7. LeanAide versus vanilla prompted Claude

| Aspect | LeanAide | `claude_vertex` |
|---|---|---|
| Syntactic validity | Invalid because of leading `4`; failed typecheck | Typechecked |
| Opaque implementation | Binds `impl`, but then computes a single expected board internally | Binds `impl`; helper functions describe the expected board and structural predicates |
| Glyph convention | Reverses the prose: `dark := "■"`, `light := "□"` | Preserves the prose: dark `□`, light `■` |
| Invalid inputs | Uses `none` for `n < 2` | Uses `none` for `n < 2` |
| Board dimensions | Enforced indirectly by constructing `n` rows of `n` cells | Stated explicitly through row and cell counts |
| No trailing whitespace/newline | Only implicit in its constructor | Stated explicitly |
| Alternation | Encoded by a concrete constructor | Stated as horizontal and vertical adjacency properties |
| Conformance to wrapper | Violates the no-helper/no-implementation intent | Also uses helpers, but its `problem_spec` is substantially more relational and readable |
| Relation to target | Its glyph polarity matches the target theorem's displayed equation but contradicts the input and target examples | Matches the input and examples, but therefore exposes the target equation's polarity bug |

The most useful conclusion is not merely that Claude emitted compilable syntax while LeanAide did not. Claude recognized this as a structured output contract and exposed the observable properties. LeanAide treated it as a definition-synthesis problem, generated an internal implementation, lost the task's unusual naming convention, and then failed at the response boundary. The case also demonstrates why semantic evaluation must inspect source/reference inconsistencies rather than relying only on agreement with the target text.
