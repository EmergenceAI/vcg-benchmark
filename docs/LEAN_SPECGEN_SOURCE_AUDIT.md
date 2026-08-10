# Lean SpecGen source audit

Audit date: 2026-07-31. The audit compared the checked-in
`datasets/specgen_lean/train.csv` with the canonical source snapshots and
matched rows by their provenance fields (`source_id` and the original source
identifier in `metadata_json`).

## Findings

| source | rows | NL result | FL result |
|---|---:|---|---|
| `amitayusht/clever` | 161 | exact | exact |
| `beneficial-ai-foundation/vericoding` | 5,658 | exact | exact after the intended removal of implementation/proof bodies |
| `sunblaze-ucb/verina` | 189 | source text retained | source theorem text retained in the exported formal field |
| `zzzzzhy/algoveri` | 65 | exact modulo trailing whitespace | exact after removing `sorry` implementation/proof blocks |

For Clever, the NL input is the source's combined `problem_spec_nl` field,
including its signature and docstring; no split-column information was lost.
The formal field is the source's `problem_spec_formal_ground_truth`.

For Vericoding, the NL input is `vc-description`. The formal output combines
`vc-preamble`, `vc-helpers`, and the theorem/specification field, while
intentionally omitting `vc-definitions` and proof bodies. The helpers are
present; this matters for rows such as `LV0000` where the theorem refers to a
helper definition.

## LB0007

`LB0007` is not a conversion error. Its original Vericoding description is
literally:

> Bignum task: DivMod. Implement the function according to the Lean
> specification.

The detailed contract is in the formal source (`ValidBitString`, `Str2Int`,
and `DivMod_spec`), and the exported row preserves that formal contract. The
natural-language source itself is unusually terse, so the benchmark inherits
that vagueness; it was not caused by dropping an NL column during dataset
construction.

## Classification of transformations

The following are intentional dataset transformations, not source errors:

* implementation definitions and `sorry` proof bodies are removed from the
  formal prompt, leaving the specification surface to be generated;
* AlgoVeri benchmark-marker code blocks are removed;
* harmless trailing whitespace is normalized.

No faithful-copy errors were found that require changing the 6,073 exported
rows. The audit should be rerun whenever source snapshots or the conversion
pipeline changes.
