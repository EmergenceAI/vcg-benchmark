# Lean SpecGen agents: literature review and implementation order

**Review date:** 2026-08-04  
**Scope:** open-source systems with a separable natural-language-to-Lean
statement/specification stage that can be invoked or re-hosted behind this
repository's one-task JSON subprocess interface. Dafny is intentionally out of
scope for this phase.

## Executive conclusion

There is not yet a crowded field of agents with published results on *code*
specification generation in Lean. The evidence divides into two groups:

1. **Direct code-SpecGen evidence:** VERINA and CLEVER. These are benchmarks
   and reference generation/evaluation pipelines, rather than polished
   standalone SpecGen agents. Their specification stages are nevertheless the
   most scientifically defensible baselines to extract first.
2. **Mathematical statement-autoformalization evidence:** LeanAide,
   RAutoformalizer, PDA/PSV, LoC-Decomp, ALA, Kimina-Autoformalizer, ATLAS,
   LongCat-Flash-Prover, and newer coding-agent workflows. These generate Lean
   statements, but almost none report VERINA or CLEVER SpecGen scores. They are
   valuable architectural ablations and transfer candidates, not established
   code-SpecGen leaders.

The recommended cheapest-first implementation sequence is:

1. **VERINA one-shot specification prompt** (one Claude call; direct benchmark).
2. **CLEVER few-shot specification generator** (one Claude call; direct
   benchmark).
3. **LeanAide `translate_def`** (one generation call in the repository's
   controlled configuration; retrieval can be toggled as an ablation).
4. **Compiler-repair SpecGen** (bounded Claude calls, modeled after PSV and
   LoC-Decomp).
5. **Retrieval-augmented SpecGen** (RAutoformalizer-style dependency retrieval,
   then one or a small number of Claude calls).
6. **Semantic critic / round-trip agent** (ALA/LoC-Decomp-style, necessarily
   multiple calls).
7. **Claude Code skill/orchestrator workflow** (Lean4-skills/OpenGauss), only
   after the smaller components establish a cost/quality frontier.

This order is based primarily on *number of paid model calls and search budget*,
because most papers do **not** report reproducible dollar cost per task. It must
not be described as a paper-reported dollar ranking. Where a paper reports an
attempt budget or efficiency result, that evidence is called out below.

## Inclusion test

A candidate is included when all four conditions are met or plausibly met:

- it emits a Lean 4 declaration/specification from natural language;
- the SpecGen/autoformalization stage can be isolated from proving;
- source code, weights, prompts, or a reproducible workflow are public under a
  usable license (license verification remains a pre-implementation gate);
- its model boundary can be replaced with Claude Code or Claude-on-Vertex, or
  the component can be called as a local subprocess/service.

“Works with Claude on Vertex” has three distinct meanings in this report:

- **Native:** already a Claude Code workflow, so Claude Code's official Vertex
  backend can be selected.
- **Bridgeable:** has a chat/completions-style or replaceable LLM client; the
  repository can proxy it to Anthropic's Vertex endpoint.
- **Model-locked:** useful as a local open-weight baseline, but replacing its
  model with Claude changes the evaluated method materially.

Claude Code officially supports Google Vertex AI, and its non-interactive CLI
can return JSON. Anthropic documents `CLAUDE_CODE_USE_VERTEX=1`; Google also
documents managed Claude APIs on Vertex. See the
[Claude Code setup](https://docs.anthropic.com/en/docs/claude-code/getting-started),
[Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code/cli-usage), and
[Google Vertex Claude documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/partner-models/use-claude).

## Shortlist

| Candidate | Distinct extractable component | Code-SpecGen evidence | Open-source status | Claude Code + Vertex fit | Priority |
|---|---|---|---|---|---:|
| VERINA reference SpecGen | one-shot prompt and output parser | **Direct:** 189 Lean coding tasks | dataset/evaluator/generation code public | bridgeable; upstream already lists Anthropic and Vertex providers | 1 |
| CLEVER few-shot SpecGen | spec generator before equivalence prover | **Direct:** 161 HumanEval-derived tasks | benchmark and evaluation code public | prompt can run unchanged through Claude/Vertex | 2 |
| LeanAide | `translate_def` / statement translation | indirect (math statement translation); local pilot exists | public Lean/Python repo | **already bridged in this repo** | 3 |
| PSV-style compiler repair | generator → Lean feedback → verifier/rerank | FormL4, not code SpecGen | PDA code/data public | bridgeable; replace generator with Claude | 4 |
| RAutoformalizer-style retrieval | dependency retriever → statement generator | ProofNet and Con-NF, not code SpecGen | Apache-2.0 code/models/data | bridgeable architecture; released generator is model-specific | 5 |
| LoC-Decomp | logical decomposition + semantic checker + Lean repair | math autoformalization only | paper links code; pin/license audit required | bridgeable multi-call workflow | 6 |
| ALA | orchestrator + Lean-tuned specialist + compiler/round-trip tools | 400 math theorems; no VERINA/CLEVER | authors state code/data public; audit required | generalist can be Claude; specialist remains local/API | 7 |
| Lean4-skills / OpenGauss | `draft`/`formalize`/`autoformalize` workflow | workflow claims; no standard code-SpecGen paper table found | public repos; license audit required | **native Claude Code** | 8 |
| Kimina-Autoformalizer-7B | local statement translator | ProofNet/PutnamBench/MathQual; not code SpecGen | weights released; harness availability varies | model-locked local baseline | later control |
| ATLAS translator | lifting + augmentation + selection pipeline | ProofNet/PutnamBench/MathQual; not code SpecGen | paper/code availability must be pinned | portable architecture, but many samples | later research |
| LongCat-Flash-Prover autoformalizer | independent agentic autoformalization mode | math autoformalization; no code-SpecGen result found | open weights/code advertised | model-locked and very large (560B MoE) | defer |
| ECP autoformalizer | feedback-driven module separate from conjecture/proof | ConstructiveBench, not code SpecGen | public modular repo | bridgeable | defer/domain mismatch |

## Direct code-SpecGen evidence

### VERINA

VERINA is the strongest primary benchmark for this project because it evaluates
code, specification, and proof generation separately and compositionally. It
contains 189 manually curated Lean coding tasks, reference implementations,
formal specifications, and positive/negative test suites. The paper reports
that the best evaluated model, o4-mini, achieved **51.0% sound-and-complete
specifications at one sample per task** (alongside 61.4% correct code and 3.6%
successful proofs). These are task-level behavioral results, not just compile
rates. [Paper](https://arxiv.org/abs/2505.23135) and
[repository](https://github.com/sunblaze-ucb/verina).

Why extract it: its generation stage is already modular, and the public repo
documents `openai`, `anthropic`, `vertex_ai`, Together, and OpenAI-compatible
providers. The cheapest faithful configuration is pass@1, temperature 0, one
specification-only request, with no proof generation. This should be the first
new adapter and should preserve VERINA's native soundness/completeness metrics.

Important limitation: the 51.0% figure belongs to o4-mini, not Claude and not a
named agent scaffold. A Claude implementation is a new experimental result.

### CLEVER

CLEVER has 161 curated, HumanEval-derived Lean tasks. Its first stage generates
a specification and then proves it equivalent to a held-out human-written
specification; its second stage generates an implementation and proves it
correct. The paper reports that the evaluated few-shot and agentic methods
solve at most **1/161 end-to-end** tasks and emphasizes that specification
equivalence proofs are harder than implementation-correctness proofs. It uses a
600-second pass budget and separately records compilation and kernel-accepted
proofs. [Paper](https://arxiv.org/abs/2505.13938),
[benchmark](https://github.com/trishullab/clever), and
[evaluation code](https://github.com/trishullab/clever-prover).

Why extract it: the few-shot specification generator is explicitly separated
from the isomorphism prover. For this phase, run only the former as a SpecGen
agent and score with this repository's Lean metrics; later add CLEVER's native
equivalence-certification track. One model call makes it cheaper than any
repair or proof-carrying variant.

Important limitation: CLEVER's headline end-to-end number is not a standalone
SpecGen accuracy. The report should never turn 1/161 into a SpecGen score.

## Transfer candidates with published statement-autoformalization evidence

### LeanAide

LeanAide exposes translation tasks and is unusually easy to isolate: this
repository already calls `translate_def` through `scripts/leanaide_agent.py`
and routes its OpenAI-compatible requests to Claude on Vertex through
`scripts/leanaide_vertex_server.py`. That makes compatibility demonstrated,
not hypothetical. It can generate a proposition-valued definition without
running the downstream proof workflow.

Recommendation: retain it as the first structured-agent baseline, but label
repository results separately from paper results. Run three controlled
variants: no retrieval/one response, retrieval/one response, and bounded
compiler repair. The first is the cheapest and is the locally documented
configuration.

### RAutoformalizer

RAutoformalizer retrieves Lean library dependencies and conditions a 7B
generator on them. Its official Apache-2.0 repository pins Lean 4, Mathlib,
REPL, LeanDojo, and datasets. Reported autoformalization scores are:

| Base model | Method | ProofNet | Con-NF |
|---|---|---:|---:|
| InternLM2-Math-Base 7B | no retrieval | 16.58% | 4.58% |
| InternLM2-Math-Base 7B | learned retrieval | 18.18% | 16.86% |
| InternLM2-Math-Base 7B | oracle dependencies | 31.28% | 55.36% |
| DeepSeekMath 7B | no retrieval | 15.24% | 4.27% |
| DeepSeekMath 7B | learned retrieval | 17.91% | 15.30% |
| DeepSeekMath 7B | oracle dependencies | 32.62% | 59.00% |

The reproduction command uses eight tries; therefore these figures should not
be compared to VERINA pass@1. The same repo reports its semantic-equivalence
metric at 90.5% accuracy on a 200-example human-equivalence set, while plain
typechecking scores 35% accuracy because it has 100% recall and poor precision.
[Official implementation and tables](https://github.com/Purewhite2019/rethinking_autoformalization).

Extraction plan: reuse only dependency retrieval and prompt assembly, then call
Claude through the common provider boundary. This tests the architectural
contribution without pretending Claude is the released RAutoformalizer model.

### PDA / Process-Supervised Verifier (PSV)

PDA introduces FormL4 and a process-supervised verifier that uses detailed Lean
compiler feedback to improve candidate formalizations. Code and data are public
at the authors' repository. Its natural extraction boundary is candidate
generation, Lean compile diagnostics, and verifier-guided selection/repair.
[Paper](https://arxiv.org/abs/2406.01940) and
[code](https://github.com/rookie-joe/PDA).

Vertex fit is good at the orchestration level: Claude can generate and repair;
Lean remains the deterministic tool. The learned PSV is model-specific, so an
LLM critic is an approximation and must receive a new adapter name. Implement a
two-call maximum initially (draft + one repair) to make cost interpretable.

### LoC-Decomp

LoC-Decomp decomposes a natural-language statement into logical concepts,
generates a Lean template, checks semantic consistency, compiles it, and
iteratively repairs both semantic and compiler failures. This is a particularly
good architecture for code contracts because preconditions, postconditions,
domains, and return relations can become explicit concept slots.
[ICLR 2026 paper](https://openreview.net/pdf?id=0KFQ4F9YEH).

It is inherently more expensive than one-shot and single-repair systems: at
least decomposition, generation, checking, and possibly multiple correction
calls. Include only after the compiler-repair baseline, with hard per-stage call
and token budgets. No VERINA/CLEVER result was found.

### Agentic Lean Autoformalization (ALA)

ALA uses a generalist orchestrator, a Lean-specialized model, Lean tools, and a
round-trip semantic comparison. The authors report over 50% translation success
on a 400-theorem benchmark with few tool calls and state that code/data are
public. [OpenReview entry](https://openreview.net/forum?id=DNunBkhEUx).

Claude can replace the generalist and tool orchestrator via Vertex, while the
Lean-specialist can remain a local service. This is a useful heterogeneous
baseline, but the two-model design and semantic round trip put it behind
single-model repair in cheapest-first order. Audit the exact release and
license before implementation.

### Kimina, ATLAS, and LongCat

Kimina releases an open 7B autoformalization model. The project reports
miniF2F prover results above 80%, but that headline is a **proof** result, not
the autoformalizer's statement accuracy. The model is valuable as a cheap local
control, not as a Claude/Vertex agent. [Official repository](https://github.com/MoonshotAI/Kimina-Prover-Preview).

ATLAS reports statement-translation pass rates on three mathematical
benchmarks. Its reported translator reaches pass@1/pass@8/pass@32 of
39.46/67.28/78.71 on ProofNet, 23.16/55.51/72.93 on PutnamBench, and
22.75/45.85/58.23 on MathQual. These results use sampling and are not code
SpecGen results. [NeurIPS 2025 paper](https://papers.neurips.cc/paper_files/paper/2025/file/5159aaee380391c366b27994ed225e4f-Paper-Conference.pdf).

LongCat-Flash-Prover explicitly separates autoformalization, sketching, and
proving and integrates Lean tool feedback. It is open-weight but a 560B MoE,
and the paper's widely reported efficiency figures—72 attempts for 97.1% on
miniF2F and up to 220 attempts on harder proving benchmarks—are proof search,
not code-SpecGen cost. It should be deferred until a local-inference track is
desired. [Paper](https://arxiv.org/abs/2603.21065) and
[repository](https://github.com/meituan-longcat/LongCat-Flash-Prover).

## Claude Code-native workflows

The public Lean4-skills project provides distinct `draft`, `formalize`, and
`autoformalize` workflows. Its cycle is Plan → Work → Checkpoint → Review →
Replan; statement/header changes are confined to formalization modes. It has a
native Claude Code plugin, so Vertex compatibility follows directly from
Claude Code's supported backend. [Repository and workflow description](https://github.com/cameronfreer/lean4-skills).

OpenGauss is an orchestration shell over those skills, adding managed child
agents, project setup, tracking, and recovery; it says its default
autoformalization backend is Claude Code. [OpenGauss README](https://github.com/math-inc/OpenGauss/blob/main/README.md).

These are attractive realistic-agent baselines but poor first experiments:
their dynamic number of turns, tool calls, spawned workers, and wall time make
cost attribution harder. Extract `draft` first, then a bounded
`autoformalize --max-cycles N` equivalent. Capture the complete Claude Code
JSON event stream and tool trace, not just the final file.

## Systems excluded from the implementation shortlist

- Proof-only agents (COPRA by itself, Lean-STaR, DeepSeek-Prover, OProver,
  ProofFlow, most Lean theorem-proving agents): their input statement is fixed,
  so they do not provide a SpecGen component.
- End-to-end repository proof agents with immutable specifications (for
  example Vero-style tasks): useful later for ProofGen, not this phase.
- Closed services without an extractable implementation or API contract:
  scientifically difficult to pin and re-host.
- Geometry-only or domain-specific translators: Lean-compatible but not a
  sensible first transfer target for general program contracts.
- Benchmarks alone (ProofNet, miniF2F, PutnamBench, FormL4, Con-NF): evaluation
  resources, not agents.

## Cost evidence and cheapest-first policy

### What the literature supports

The reviewed papers usually report pass@k, attempt counts, time limits, or
model size—not per-task tokens and dollar cost. Consequently:

- VERINA's cited result is explicitly one sample per task.
- CLEVER uses a 600-second evaluation budget for proof-bearing outputs.
- RAutoformalizer's public reproduction uses 8 tries.
- ATLAS reports pass@1, pass@8, and pass@32.
- LongCat's prominent sample-efficiency numbers concern proving and still use
  tens to hundreds of attempts.
- ALA says “few tool calls” but does not provide a sufficiently precise dollar
  basis in the accessible primary entry.

No defensible cross-paper dollar table can be constructed from those facts.
Model prices also change, and local open-weight inference cost depends on
hardware and utilization. The benchmark should therefore order implementations
by a predeclared budget proxy, then measure actual cost itself.

### Required budget record

Every adapter should emit:

- provider and exact model ID;
- model calls, tool calls, compiler invocations, and generated candidates;
- uncached/cached input tokens and output tokens;
- wall-clock latency;
- Vertex billed cost calculated from a versioned price snapshot;
- local GPU model, GPU-hours, peak memory, and amortization assumption;
- stop reason and configured caps.

Compare methods at fixed envelopes: `1 call`, `2 calls`, `<=4 calls`, and a
fixed dollar ceiling. Report a quality-cost Pareto frontier rather than a
single cost-normalized leaderboard.

## Benchmark and metric plan

### Primary code-SpecGen track

1. **VERINA-189:** native positive/negative behavioral tests; soundness,
   completeness, both, pass@1; Lean compile rate.
2. **CLEVER-161:** compile rate plus native bidirectional specification
   certification when the official adapter is ready; until then label BEq+ or
   other equivalence checks as adapted metrics.
3. **Repository corpus:** retain source-stratified results for CLEVER, VERINA,
   AlgoVeri, and VeriCoding. Do not micro-average them without eligibility and
   coverage counts.

### Secondary statement-transfer track

Use ProofNet-Lean4 and FormL4 only to check whether an architecture still
behaves like the source paper. Those scores should be in a separate table from
code-SpecGen. Con-NF is useful for retrieval stress testing but requires its
own pinned environment.

### Minimum metrics

- response/provider success and exact call/token/cost record;
- standalone Lean typecheck in a pinned toolchain;
- placeholder, axiom, `opaque`, contradiction, and vacuity checks;
- signature and declaration-shape preservation;
- VERINA native behavioral soundness/completeness;
- reference equivalence only where its applicability contract holds;
- human audit on a fixed stratified subset, blind to agent identity.

Compilation alone is inadequate. RAutoformalizer's human-equivalence study and
newer statement-formalization work both show that typechecking has high recall
but cannot establish faithfulness. A recent 400-entry study reports a
tool-augmented agent at 89.5% compilation but only 60.5% consensus faithfulness,
a 29-point gap. [Beyond Compilation](https://arxiv.org/abs/2606.31002).

## Concrete adapter contract for this repository

The existing subprocess boundary is sufficient. Each new adapter should read a
single normalized task JSON and write:

```json
{
  "output": "def problem_spec ...",
  "raw_output": "exact provider or agent transcript reference",
  "metadata": {
    "provider": "vertex-ai",
    "model": "exact-model-id",
    "method": "verina-one-shot",
    "method_revision": "git-sha-or-prompt-hash",
    "calls": 1,
    "compiler_calls": 0,
    "input_tokens": 0,
    "output_tokens": 0,
    "stop_reason": "completed"
  }
}
```

For Claude Code workflows, invoke the non-interactive CLI with JSON output in a
temporary per-task Lean project, allow only the tools declared by the method,
and copy the final artifact to stdout. Never let the agent see the reference
specification or evaluator tests. Pin Claude Code version, skill commit, Lean,
Mathlib, prompts, tool permissions, maximum turns, and maximum spend.

## Recommended experiment sequence

### Phase A — direct, cheap baselines

Implement and run on a fixed 20-task stratified pilot, then all eligible rows:

1. current one-pass Claude prompt;
2. VERINA official specification prompt;
3. CLEVER official few-shot specification prompt;
4. LeanAide one-response/no-retrieval.

All four use one paid generation call per task in the intended configuration.
This isolates prompt/scaffold effects before introducing search.

### Phase B — controlled marginal components

Starting from the best Phase A prompt, add exactly one component at a time:

1. one compiler-feedback repair;
2. retrieved Lean declarations;
3. logical-contract decomposition;
4. semantic round-trip critic;
5. selection among `k` candidates.

Run each at matched model and cost caps. This makes “agent improvement” an
identifiable claim rather than a comparison between unrelated model budgets.

### Phase C — full agents and local models

Run bounded Lean4-skills/OpenGauss, ALA-style heterogeneous orchestration, and
local Kimina/LongCat controls only after Phases A–B. Their job is to test
whether dynamic orchestration or specialized weights move the Pareto frontier.

## Pre-implementation gates

- Pin every upstream revision and record license/SPDX information for code,
  weights, and data separately.
- Reproduce one published source-domain result before adapting the method.
- Confirm the adapter can disable retrieval of benchmark/reference artifacts.
- Add a contamination test: no task ID, reference spec, tests, or neighboring
  dataset row may enter the model context.
- Preserve raw transcripts and immutable generations so evaluator changes do
  not trigger paid regeneration.
- Define retry policy: infrastructure retries do not count as candidates;
  model-directed repairs do.
- Require a cost cap and candidate cap for every agent.
- Keep direct code-SpecGen, mathematical autoformalization, and proof-generation
  results in separate report sections.

## Bottom line

The best next implementation is not the largest autoformalizer. It is the
official VERINA specification-only baseline, followed by CLEVER's standalone
few-shot spec generator and the already integrated LeanAide configuration.
Those three give direct relevance, low and interpretable cost, and clean
component boundaries. Compiler repair and retrieval should then be layered on
as controlled ablations. Full Claude Code agent workflows come later, once the
benchmark can attribute both quality and cost to each added capability.
