# Lean ProofGen metric research and provenance

Proof generation completes a fixed Lean theorem, so the statement-equivalence
metrics used for SpecGen (BEq+, GTED, and LeanScorer) do not apply.

## Implemented metrics

| Metric | Dataset-free | Implementation basis |
| --- | --- | --- |
| `proof_valid`, `pass_at_1` | yes | Lean acceptance, as used by miniF2F, LeanDojo/ReProver, Goedel-Prover, and VeriSoftBench. The wrapper assembles the fixed context and generated completion, invokes Lean, and rejects generated escape hatches. |
| `no_proof_placeholders` | yes | Lean validation guidance and benchmark evaluators that reject `sorry` completions. It scans generated text for `sorry`, `admit`, new `axiom`/`opaque` declarations, and bodyless helper theorems. |
| `proof_token_count` | yes | ProofOptimizer's Lean-token proof-length metric: comments and formatting are ignored and long identifier names are not penalized. |
| `proof_line_count` | yes | Non-empty, non-comment proof lines. |
| `helper_lemma_count`, `have_count` | yes | Structural statistics that distinguish direct proofs from decomposition into top-level or local lemmas. |
| `reference_proof_token_count`, `proof_token_ratio` | no | Applies the same token measure to the bundled reference completion. |
| `proof_token_reduction` | no | ProofOptimizer `red@1`: `1 - generated_tokens/reference_tokens`; emitted only for mechanically valid generated proofs. |

`estimate_pass_at_k(n, c, k)` exposes the standard unbiased estimator
`1 - C(n-c,k)/C(n,k)`. The current black-box protocol emits one sample per task,
so row-level reporting is `pass_at_1`; multi-sample experiments can aggregate
with this API.

## Primary sources and open implementations

- miniF2F: https://github.com/openai/miniF2F
- LeanDojo/ReProver: https://github.com/lean-dojo/ReProver
- Goedel-Prover: https://github.com/Goedel-LM/Goedel-Prover
- VeriSoftBench: https://github.com/utopia-group/VeriSoftBench
- ProofOptimizer metric definition: https://proof-optimizer.github.io/
- Canonical unbiased pass@k estimator:
  https://github.com/openai/human-eval/blob/master/human_eval/evaluation.py
- Lean proof validation:
  https://lean-lang.org/doc/reference/latest/ValidatingProofs/

## Limitations

- VeriSoftBench rows require the original repository named by
  `metadata.lean_root`. Without its pinned Lake workspace, correctness is
  unavailable—not guessed from source text.
- Static escape-hatch scanning protects ordinary benchmark use but is not a
  hostile-code sandbox. Untrusted submissions need comparator-based evaluation
  and external checking.
- Token concision is a reproducible proxy, not human readability. Automation
  can make a proof short but opaque, so structural counts remain separate and
  are not folded into an arbitrary composite score.
