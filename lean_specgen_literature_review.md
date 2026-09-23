# Open-Source Lean Specification-Generation Agents

This is the delivery copy of the literature and integration review. It evaluates paper-cited systems that generate Lean theorem statements, definitions, or declaration skeletons from informal inputs and asks whether each can realistically be wrapped as a benchmark black box.

## Bottom line

**Start with LeanFlow.** It is the best combination of genuine spec generation, a citable paper, Apache-2.0 code, a headless CLI, and OpenAI-compatible provider support. **MASA** is the best theorem-level architecture and already has an OpenAI abstraction, but its repository lacks a clear license, so it is not safe to reuse yet. **AutoformBot** is the strongest permissively licensed document-scale alternative. **Numina-Lean-Agent** is the natural Claude Code comparator. **LeanEuclid** is a useful specialized geometry baseline.

No candidate currently offers a polished, canonical REST endpoint with a simple `informal_text -> Lean declaration` contract. Plan on a thin isolated subprocess/container wrapper around each harness.

If you also want very simple non-agent baselines, **Kimina-Autoformalizer-7B** already supports an OpenAI-compatible serving interface, while **Herald Translator** provides batch JSON input/output plus Lean checking. They are easier to call than most full agents, but should be reported as translator baselines rather than agent harnesses.

## Ranked integration matrix

| Rank | System | Specgen input/output | Callable surface and backend | License | Verdict |
|---:|---|---|---|---|---|
| 1 | **LeanFlow** | LaTeX/PDF/document → source-linked Lean declarations, with `sorry` permitted before proving | Headless CLI; direct providers, Codex, OpenAI-compatible endpoints, vLLM/Ollama/llama.cpp | Apache-2.0 | **Pilot first** |
| 2 | **MASA** | Informal theorem statement(s) → Lean 4, iteratively criticized/refined | Python agents/notebook; OpenAI and Hugging Face abstractions | **No clear license found** | Best functional fit; block reuse pending license |
| 3 | **AutoformBot** | Markdown/LaTeX books → targets, definitions, statements, proofs | Python CLI + heavy multi-agent pipeline; GPT/Claude/Gemini credentials | MIT | Best permissive document-scale option |
| 4 | **LeanEuclid** | English Euclidean statement/proof → Lean over formal system E | Python experiment wrapper; legacy OpenAI client | MIT | Strong specialized baseline |
| 5 | **Numina-Lean-Agent** | Lean project + prompt/reference papers → formalized project | Python CLI around Claude Code; structured result files | MIT | Best Claude-native comparator |
| 6 | **Trellis** | Mathematical paper/proof → paired NL/Lean DAG with definitions/statements/proofs | Persistent Rust/Python supervisor; Codex/Claude/Gemini CLIs | PolyForm Noncommercial 1.0 | Long-horizon research only |
| 7 | **LeanMarathon** | Informal problem/paper → audited statement blueprint + proof graph | Python CLI; Codex CLI, GitHub, MCP, worktrees, often Slurm | No clear license found | Too heavy for first integration |

## Evidence by system

### LeanFlow

LeanFlow’s formalization workflows produce buildable, source-linked declarations from documents, and proof generation is separable. The official repository documents headless commands and support for arbitrary OpenAI-compatible endpoints, making it the least invasive fit for a new OpenAI backend. It is project-oriented rather than stateless, so wrap each benchmark item in an isolated Lean project and extract generated declarations and diagnostics.

Literature/code: [Milikic et al., “LeanFlow: A Case Study in Workflow-Driven Lean Autoformalization” (2026)](https://arxiv.org/abs/2607.20503); [official repository](https://github.com/epfl-lara/LeanFlow).

### MASA

MASA is closest to the exact theorem-spec task. It includes an `AutoformalizationAgent`, hard/soft critics, and formal/informal refinement agents; the source has OpenAI and Hugging Face model abstractions and batch examples. Technically it should be easy to expose as a function. Legally, public source is not enough: no clear repository license was found, so obtain author confirmation before copying or deploying it.

Literature/code: [Zhang, Valentino, and Freitas, “MASA: LLM-Driven Multi-Agent Systems for Autoformalization,” EMNLP 2025 System Demonstrations](https://aclanthology.org/2025.emnlp-demos.44/); [official repository](https://github.com/lanzhang128/multi_agent_autoformalization).

### AutoformBot

AutoformBot formalizes textbooks via an orchestrator, dependency DAG, isolated workers, reviewers, merge checks, and faithfulness graders. Its statement extractor emits explicit targets, and its MIT-licensed Python harness supports major provider credentials and Codex/Claude integration surfaces. It is credible and reproducible, but much heavier than a one-example black box. Pin the exact branch because autonomous orchestration availability has differed across repository revisions.

Literature/code: [Rammal et al., “Formalizing Mathematics at Scale” (2026)](https://arxiv.org/abs/2605.29955); [repository](https://github.com/facebookresearch/autoform-bot); [pipeline documentation](https://github.com/facebookresearch/autoform-bot/blob/main/docs/pipeline/bot.md).

### LeanEuclid

LeanEuclid separately evaluates theorem-statement and proof autoformalization and includes a Python wrapper and semantic-equivalence evaluation. It is reproducible and MIT-licensed, but restricted to Euclidean geometry and a custom formal system E rather than general Mathlib. External SMT use also warrants an independent checker and explicit labeling of its soundness boundary.

Literature/code: [Murphy et al., “Autoformalizing Euclidean Geometry,” ICML 2024](https://arxiv.org/abs/2405.17216); [repository](https://github.com/loganrjmurphy/LeanEuclid).

### Numina-Lean-Agent

Numina has `run`, `batch`, and `from-folder` modes, structured logs/results, reference-document support, and demonstrated paper-level formalization. Its main agent is Claude Code-native and expects a buildable Lean project, not a raw theorem string. Use it as the Claude backend comparator; replacing its core with OpenAI requires runner work, even though some auxiliary skills can call OpenAI.

Literature/code: [Liu et al., “Numina-Lean-Agent: An Open and General Agentic Reasoning System for Formal Mathematics” (2026)](https://arxiv.org/abs/2601.14027); [repository](https://github.com/project-numina/numina-lean-agent); [usage guide](https://github.com/project-numina/numina-lean-agent/blob/main/tutorial/usage.md).

### Trellis and LeanMarathon

Both genuinely generate/audit statement structure, not merely proofs. Both are long-running project supervisors rather than per-request APIs. Trellis supports Codex, Claude, and Gemini CLIs but needs a persistent runtime/checker and carries a noncommercial license plus a strong sandbox warning. LeanMarathon emits useful audit artifacts but is coupled to Codex CLI, GitHub, MCP servers, worktrees, and often Slurm; no clear license was found.

Literature/code: [Pegden, Trellis paper (2026)](https://arxiv.org/abs/2606.09674), [Trellis repository](https://github.com/wpegden/trellis); [Zhang, Lee, and Liu, LeanMarathon paper (2026)](https://arxiv.org/abs/2606.05400), [LeanMarathon repository](https://github.com/YuanheZ/LeanMarathon).

## Important conditional/excluded cases

- **ALA** is an exact statement-generation agent—one natural-language theorem to one compiling Lean declaration—and reports 52% accuracy in fewer than 13 tool calls. However, the paper-linked repository could not be resolved and no current license/entry point was verified. Treat it as a paper-backed design, not an obtainable harness. [Paper](https://openreview.net/forum?id=DNunBkhEUx); [NeurIPS page](https://neurips.cc/virtual/2025/loc/san-diego/122473).
- **M2F** has a genuine statement-compilation stage, but its public repository currently looks like examples/results rather than the complete runnable orchestration harness; it is CC BY-NC. [Paper](https://arxiv.org/abs/2602.17016); [repository](https://github.com/optsuite/M2F).
- **PDA** publishes data and training/compilation assets but says core autoformalizer/PSV code will be released later. [Paper](https://arxiv.org/abs/2406.01940); [repository](https://github.com/rookie-joe/PDA).
- **HERMES** internally autoformalizes English proof steps but its tool returns a correctness label, not the Lean target; it is better treated as a verifier sidecar. [Paper](https://arxiv.org/abs/2511.18760); [repository](https://github.com/aziksh-ospanov/HERMES).
- Proof-only systems that accept an existing Lean statement—e.g. LeanAgent and many DeepSeek/Kimina theorem provers—do not satisfy the specgen requirement.

## Callable translator baselines (not agents)

- **Kimina-Autoformalizer-7B** is an Apache-2.0 checkpoint with documented SGLang/OpenAI-compatible `/v1/chat/completions` serving. Pair it with a Lean checker or repair loop. [Technical report](https://arxiv.org/abs/2504.11354); [model card](https://huggingface.co/AI-MO/Kimina-Autoformalizer-7B).
- **Herald Translator** is an Apache-2.0 batch pipeline with JSON I/O, compilation checking, and optional back-translation/NLI. [ICLR 2025 paper](https://arxiv.org/abs/2410.10878); [repository](https://github.com/frenzymath/herald_translator).
- **CRAMF** is a useful retrieval-augmented architecture but has no clear repository license or polished service interface. [Paper](https://arxiv.org/abs/2508.06931); [repository](https://github.com/kahvia0526/CRAMF).

## Adapter recommendation

Normalize every harness behind one internal request/response schema:

```json
{
  "request": {
    "id": "...",
    "informal_statement": "...",
    "informal_context": null,
    "target_lean_version": "...",
    "mathlib_revision": "...",
    "timeout_s": 900,
    "seed": 0
  },
  "response": {
    "lean_declarations": "...",
    "compiles": true,
    "contains_proof_holes": true,
    "diagnostics": [],
    "model_calls": [],
    "artifacts": {},
    "termination": "success"
  }
}
```

Run each task in an isolated directory/container; pin Lean, Mathlib, harness commit, model, and prompts; retain raw traces; cap time/tokens/tool calls; and independently invoke `lake env lean`. Report compilation and semantic faithfulness separately: Lean checks that a generated target is meaningful and well typed, not that it faithfully captures the English claim.

The size of that distinction is empirically important: [“Beyond Compilation”](https://arxiv.org/abs/2606.31002) reports 89.5% compilation but only 60.5% consensus faithfulness for a tool-augmented statement-formalization agent, a 29-point gap. Include a semantic judgment/equivalence field and source-alignment trace in the adapter response.

## Recommended sequence

1. Implement the generic subprocess/container adapter and integrate LeanFlow.
2. Add LeanEuclid as a compact regression baseline.
3. Add AutoformBot for a separate document-scale track.
4. Add Numina when the Claude Code backend is in scope.
5. Ask MASA’s authors for an explicit license; if permissive, promote it to the theorem-level primary.
6. Reserve Trellis and LeanMarathon for a long-horizon track with separate cost/security/licensing controls.

This review is current to 2026-09-04. Recheck repository branches and licenses before integration.
