# Open-Source Lean Specification-Generation Agents: Literature and Integration Review

Audience: VCG benchmark/backend engineering team\
Date: 2026-09-04\
Scope: systems that generate Lean specifications (theorem statements, definitions, or declaration skeletons) from informal inputs, have a literature citation, and expose source code or a source-visible harness.

## Executive answer

The strongest immediate candidate for a benchmark-facing black-box adapter is **LeanFlow**. It is paper-backed, Apache-2.0, headless, and supports OpenAI-compatible endpoints as well as Codex and local serving. **MASA** is the closest match to a one-item natural-language-to-Lean-statement agent and already contains an OpenAI abstraction, but no repository license was visible, so it should not be incorporated until the authors clarify reuse terms. **AutoformBot** is the strongest permissively licensed choice for textbook/document-scale autoformalization, although its orchestration is much heavier than a stateless benchmark call. **Numina-Lean-Agent** is the best Claude Code-native comparator. **LeanEuclid** is a good, reproducible domain-specific baseline. **Trellis** and **LeanMarathon** are capable long-horizon systems but operationally heavy; Trellis is also noncommercial source-available rather than conventionally open source.

No reviewed system currently exposes a polished REST endpoint with a canonical `informal_text -> Lean declaration` response contract. The practical integration pattern is therefore a thin container/subprocess adapter that normalizes input files, invokes the harness, extracts declarations and logs, then independently recompiles the output.

For low-friction black-box baselines, two non-agent translators are also unusually relevant: **Kimina-Autoformalizer-7B** already serves an OpenAI-compatible chat-completions endpoint, and **Herald Translator** exposes batch JSON input/output with compilation and optional back-translation/NLI. They should be labeled translator baselines rather than agents, but may be easier to wire than every agent harness reviewed here.

## Inclusion rule

Included systems must (1) generate the formal target/specification rather than only prove a supplied Lean theorem, (2) have a public implementation or source-visible harness, and (3) have a directly associated paper/preprint. A system can appear as “conditional” when it meets the scientific criteria but fails licensing, discoverability, or callable-harness requirements.

## Ranked candidates

| Rank | System | Actual specgen surface | Harness / backend fit | License | Literature | Recommendation |
|---:|---|---|---|---|---|---|
| 1 | LeanFlow | LaTeX/PDF/document to source-linked Lean declarations, intentionally allowing `sorry` before proof completion | Headless CLI; direct providers, Codex, OpenAI-compatible base URL, vLLM/Ollama/llama.cpp | Apache-2.0 | Milikic et al., 2026 | **Pilot first** |
| 2 | MASA | One or batches of informal statements to Lean 4, with critic/refinement agents | Python agent classes and notebook; OpenAI and Hugging Face abstractions | **No clear license found** | Zhang et al., EMNLP 2025 demos | Best architecture fit; block reuse pending license |
| 3 | AutoformBot | Markdown/LaTeX books to extracted targets, Lean definitions, statements, and proofs | Python CLI and multi-agent pipeline; GPT/Claude/Gemini credentials; Codex/Claude plugin surfaces | MIT | Rammal et al., 2026 | Best permissive document-scale option |
| 4 | LeanEuclid | English Euclidean theorem statements/proofs to Lean 4 over formal system E | Reproducible Python experiment wrapper; legacy OpenAI client | MIT | Murphy et al., ICML 2024 | Strong domain-specific baseline |
| 5 | Numina-Lean-Agent | Broad paper/project formalization; primarily starts from a Lean project plus prompt/reference documents | Python CLI (`run`, `batch`, `from-folder`) around Claude Code; structured result files | MIT | Liu et al., 2026 | Claude-native comparator; moderate specgen fit |
| 6 | Trellis | Natural-language mathematical paper/proof to a DAG of paired NL/Lean definitions and theorem statements with proofs | Rust/Python CLI supervisor; Codex, Claude, Gemini CLIs; not a stateless API | PolyForm Noncommercial 1.0 | Pegden, 2026 | Research/noncommercial long-horizon evaluation only |
| 7 | LeanMarathon | Informal problem/paper to audited target-statement blueprint and completed Lean proof graph | Python CLI; Codex CLI, GitHub workflows, MCP servers, worktrees, often Slurm | No clear license found | Zhang et al., 2026 | Too operationally heavy for initial benchmark adapter |

## Candidate notes

### 1. LeanFlow

LeanFlow is the best match to the desired deployment architecture. Its formalization workflows accept LaTeX or PDF inputs and produce buildable, source-linked Lean declarations; proof generation is a separate workflow, so the statement-generation output can be captured before proof search. The repository documents headless commands such as `leanflow workflow formalize paper.tex` and `leanflow workflow autoformalize ...`, and advertises direct provider APIs, Codex, and arbitrary OpenAI-compatible endpoints. That makes model transport separable from workflow logic.

Integration caveat: it is document/project oriented, not a pure function. The wrapper should create one isolated Lean project per benchmark item, invoke the CLI, and extract generated declarations plus provenance and diagnostics.

Sources: [LeanFlow paper, “A Case Study in Workflow-Driven Lean Autoformalization”](https://arxiv.org/abs/2607.20503); [official LeanFlow repository](https://github.com/epfl-lara/LeanFlow).

### 2. MASA

MASA is the closest conceptual match to theorem-spec generation. Its `AutoformalizationAgent` is paired with hard/soft critics and formal/informal refinement agents; the published implementation supports Lean 4 and Isabelle. The source exposes Python classes for OpenAI and Hugging Face models and a notebook that processes informal statements iteratively, which should be straightforward to refactor into a service function.

The blocker is legal, not technical: a clear license was not found at the repository root during this review. Public source alone does not grant reuse rights. Treat it as a reproducible research reference until the authors add or confirm a license.

Sources: [Zhang, Valentino, and Freitas, “MASA: LLM-Driven Multi-Agent Systems for Autoformalization,” EMNLP 2025 System Demonstrations](https://aclanthology.org/2025.emnlp-demos.44/); [official MASA repository](https://github.com/lanzhang128/multi_agent_autoformalization).

### 3. AutoformBot

AutoformBot turns LaTeX/Markdown textbook material into verified Lean definitions, statements, and proofs using an orchestrator, task DAG, isolated worker worktrees, reviewers, merge checks, and faithfulness grading. It has a Python statement-extraction command that emits `targets.yaml`, making the statement boundary explicit. It supports Anthropic, OpenAI, and Gemini credentials, and the repository includes Codex/Claude integration surfaces.

This is a strong permissive option for corpus-scale evaluation, but expensive for single-example latency. Also pin the exact branch/version: documentation indicates autonomous orchestration may live on an opt-in execution branch rather than the default branch at some revisions.

Sources: [Rammal et al., “Formalizing Mathematics at Scale”](https://arxiv.org/abs/2605.29955); [official AutoformBot repository](https://github.com/facebookresearch/autoform-bot); [pipeline documentation](https://github.com/facebookresearch/autoform-bot/blob/main/docs/pipeline/bot.md).

### 4. LeanEuclid

LeanEuclid is a clean specialized baseline for Euclidean geometry. It separately evaluates theorem-statement autoformalization and proof autoformalization, provides a Python wrapper reproducing the experiments, and includes semantic equivalence evaluation between generated and reference statements. It uses a custom Lean implementation of formal system E and external SMT tooling, so results are not representative of general Mathlib formalization. The repository also notes soundness limitations introduced by external symbolic reasoning; retain independent checking and label the domain restriction.

Sources: [Murphy et al., “Autoformalizing Euclidean Geometry,” ICML 2024](https://arxiv.org/abs/2405.17216); [official LeanEuclid repository](https://github.com/loganrjmurphy/LeanEuclid).

### 5. Numina-Lean-Agent

Numina-Lean-Agent is a mature, MIT-licensed Claude Code harness with CLI modes, machine-readable per-round results, Lean checks, and support for paper reference files. It demonstrated paper-level formalization, but its normal task starts from a file/folder inside a buildable Lean project rather than a single raw informal statement. The main reasoning loop is Claude Code-native. OpenAI is used only by optional supporting skills unless the runner is replaced; therefore it is best used as the Claude backend comparator, not the first OpenAI adapter.

Sources: [Liu et al., “Numina-Lean-Agent: An Open and General Agentic Reasoning System for Formal Mathematics”](https://arxiv.org/abs/2601.14027); [official repository](https://github.com/project-numina/numina-lean-agent); [CLI/configuration guide](https://github.com/project-numina/numina-lean-agent/blob/main/tutorial/usage.md).

### 6. Trellis

Trellis is a deterministic-supervisor architecture for long-horizon autoformalization. It maintains a proof tablet/DAG whose nodes pair natural-language and Lean definitions or theorem statements and enforces verification and progress rules. The CLI supports configured Codex, Claude, and Gemini agent CLIs, with Codex as the documented default. It is callable, but expects a persistent runtime, checker server, project repository, and paper source rather than one request/response.

Its license is PolyForm Noncommercial 1.0. Thus it is source-available and usable for qualifying research/noncommercial work, but should not be described as permissively open source or incorporated into a commercial backend without a separate license. The repository also warns that autonomous agents run in high-permission mode and recommends dedicated machines.

Sources: [Pegden, “(Auto)formalization is supposed to be easy: Trellis process semantics for spelling out rigorous proofs”](https://arxiv.org/abs/2606.09674); [official Trellis repository](https://github.com/wpegden/trellis); [project page](https://www.math.cmu.edu/~wes/trellis.php).

### 7. LeanMarathon

LeanMarathon explicitly separates target construction/review from proof work, so it has genuine specgen functionality. Its published CLI produces audit artifacts and machine-readable results, but the runtime is coupled to Codex CLI, GitHub issues/PRs, worktrees, multiple MCP services, and sometimes Slurm. This is suitable for long-horizon systems research, not a first-pass stateless benchmark service. A clear repository license was not found during review, which is an additional adoption blocker.

Sources: [Zhang, Lee, and Liu, “LeanMarathon: Toward Reliable AI Co-Mathematicians through Long-Horizon Lean Autoformalization”](https://arxiv.org/abs/2606.05400); [official LeanMarathon repository](https://github.com/YuanheZ/LeanMarathon).

## Conditional / excluded systems

- **ALA** is scientifically the exact task: one natural-language theorem statement to one compiling Lean declaration ending in `:= by sorry`, with Lean feedback and specialist/generalist agents. The paper reports 52% accuracy in fewer than 13 tool calls. However, the paper’s linked GitHub path could not be resolved during this review and no current canonical repository/license/entry point was verified. Do not count it as an obtainable black-box implementation yet. Sources: [NeurIPS 2025 page](https://neurips.cc/virtual/2025/loc/san-diego/122473), [OpenReview paper](https://openreview.net/forum?id=DNunBkhEUx).
- **M2F** has a strong paper and genuine statement-compilation stage, but the public repository presently exposes examples/results rather than a clearly runnable full orchestration harness; it is also CC BY-NC 4.0. Sources: [M2F paper](https://arxiv.org/abs/2602.17016), [repository](https://github.com/optsuite/M2F).
- **PDA / Process-Driven Autoformalization** has code/data for FORM4 and process-supervised verification, but its repository states that core autoformalizer/PSV releases are forthcoming; it is not currently a defensible black-box agent. Sources: [paper](https://arxiv.org/abs/2406.01940), [repository](https://github.com/rookie-joe/PDA).
- **HERMES** exposes an attractive `verify_one_mathematical_step` tool that internally autoformalizes an English proof step, but its public contract returns correctness labels, not the generated Lean specification. It is useful as a verification sidecar, not as the benchmark’s specgen system. Sources: [paper](https://arxiv.org/abs/2511.18760), [repository](https://github.com/aziksh-ospanov/HERMES).
- LeanAgent, DeepSeek-Prover, Kimina-Prover, theorem-proving variants of Numina, and similar systems primarily accept an existing formal Lean statement and search for a proof. They should not be labeled specgen without a separate statement-generation stage.

## Callable non-agent baselines

- **Kimina-Autoformalizer-7B** is an Apache-2.0 open checkpoint whose model card documents local SGLang serving through an OpenAI-compatible `/v1/chat/completions` interface. It is probably the lowest-effort literal input/output baseline, but it is a model rather than an agent; pair it with an independent Lean verifier or iterative repair wrapper. Literature/code: [Kimina-Prover Preview technical report](https://arxiv.org/abs/2504.11354), [model card](https://huggingface.co/AI-MO/Kimina-Autoformalizer-7B).
- **Herald Translator** is an Apache-2.0 batch pipeline with `input.json -> output.json`, Lean compilation checking, and optional back-translation/NLI. It uses local vLLM and is a translator/verifier pipeline rather than an autonomous tool-using agent. Literature/code: [Gao et al., “Herald: A Natural Language Annotated Lean 4 Dataset,” ICLR 2025](https://arxiv.org/abs/2410.10878), [translator repository](https://github.com/frenzymath/herald_translator).
- **CRAMF** is a retrieval-augmented formalization architecture tested with GPT-4o and several open translators, but its sparse repository has no clear license or service interface. Treat it as a design reference, not an integration target. Literature/code: [paper](https://arxiv.org/abs/2508.06931), [repository](https://github.com/kahvia0526/CRAMF).

## Recommended benchmark adapter contract

Use a stable internal schema independent of each harness:

```json
{
  "request": {
    "id": "string",
    "informal_statement": "string",
    "informal_context": "string|null",
    "target_lean_version": "string",
    "mathlib_revision": "string",
    "timeout_s": 900,
    "seed": 0
  },
  "response": {
    "lean_declarations": "string",
    "compiles": true,
    "contains_proof_holes": true,
    "diagnostics": [],
    "model_calls": [],
    "artifacts": {},
    "termination": "success|timeout|agent_error|compile_error"
  }
}
```

Every adapter should run in an isolated working directory/container, pin Lean and Mathlib, preserve raw transcripts, cap wall time/tokens/tool calls, and run an independent `lake env lean` check after the agent exits. Score statement compilation separately from semantic faithfulness. Compilation alone is insufficient: recent work repeatedly shows that a Lean-valid target can weaken, omit, or alter the intended claim.

This is not a marginal concern: [“Beyond Compilation”](https://arxiv.org/abs/2606.31002) reports a tool-augmented statement-formalization agent at 89.5% compilation but only 60.5% consensus faithfulness—a 29-point gap. Add a semantic judgment/equivalence field to the normalized response and retain the source-to-output alignment trace.

## Implementation sequence

1. Build a generic subprocess/container adapter and implement **LeanFlow** first.
2. Add **LeanEuclid** as a small, domain-specific regression baseline.
3. Add **AutoformBot** only for document/corpus-scale tracks; avoid comparing its full-book mode directly with single-theorem agents.
4. Add **Numina-Lean-Agent** when the Claude Code backend becomes an evaluation target.
5. Contact MASA authors for an explicit license; if permissive, prioritize it as the cleanest theorem-level agent.
6. Keep Trellis/LeanMarathon in a long-horizon track with separate cost, security, and licensing review.

## Limitations and stopping rule

This review is current to 2026-09-04 and relies on papers, official project pages, repositories, and repository documentation. Rapidly changing branches and licenses should be rechecked immediately before integration. “Open source” was interpreted strictly enough to flag absent or noncommercial licenses rather than treating public GitHub visibility as blanket reuse permission. Research stopped after the main paper-linked Lean autoformalization systems were classified and additional searches mostly returned datasets, generated Lean libraries, proof-only agents, or systems lacking a callable released harness.
