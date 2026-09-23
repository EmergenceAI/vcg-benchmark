#!/usr/bin/env python3
"""Run CLEVER's exact upstream few-shot SpecGen tool on Claude Vertex.

CLEVER's system prompt, demonstrations, task formatter, and response parser are
loaded from the pinned clever-prover checkout.  Only its model transport is
replaced because upstream's SimplePrompter supports Bedrock/OpenAI, not Claude
on Vertex.
"""

from __future__ import annotations

import json
import logging
import sys
import types
from typing import Any

from upstream_agent_common import (
    emit_error,
    env,
    file_sha256,
    read_task,
    require_upstream_repo,
    require_revision,
    vertex_config,
)


UPSTREAM_COMMIT = "99593c2e983a233e51e6f1d3a29b8b5224050e4b"
BENCHMARK_UPSTREAM_COMMIT = "7d0e80f5b35383126148267c8bfbbd6fe8ff2309"


class ClaudeVertexPrompter:
    """Provider-only replacement using the configured OpenAI/Vertex transport."""

    def __init__(self, system_prompt_path: str, example_prompt_path: str):
        from copra.prompt_generator.dfs_agent_grammar import DfsAgentGrammar

        grammar = DfsAgentGrammar(user_name="example_user", agent_name="example_assistant")
        main = grammar.get_openai_main_message(system_prompt_path, "system")
        examples = grammar.get_openai_conv_messages(example_prompt_path, "system")
        self.system_messages = [main] + examples
        self.last_usage: dict[str, Any] = {}

    def run_prompt(self, message: str) -> list[dict[str, str]]:
        from llm_provider import call_model_messages

        messages = self.system_messages + [{"role": "user", "content": message}]
        text, usage, _ = call_model_messages(
            messages,
            max_tokens=int(env("CLEVER_MAX_OUTPUT_TOKENS", env("CLEVER_VERTEX_MAX_TOKENS", "5000"))),
            temperature=float(env("CLEVER_TEMPERATURE", env("CLEVER_VERTEX_TEMPERATURE", "0.75"))),
            stop_sequences=["[END]"],
        )
        self.last_usage = usage
        return [{"role": "assistant", "content": text}]


def run_with_signature(
    task: dict[str, Any],
    *,
    spec_signature: str,
    method: str,
    extra_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run CLEVER's upstream prompt/tool/parser for a supplied Lean signature."""
    prover_repo = require_upstream_repo(
        "VCG_CLEVER_PROVER_REPO", ".external-tools/clever-prover"
    )
    prover_revision = require_revision(prover_repo, UPSTREAM_COMMIT)
    sys.path.insert(0, str(prover_repo / "src"))
    # SpecGeneratorTool imports SimplePrompter only for its type annotation.
    # Avoid importing CLEVER's unrelated OpenAI/Bedrock transports, whose
    # transitive CoPrA API has drifted since this pinned checkout.
    prompter_module_name = "clever_prover.prompters.simple_prompter"
    if prompter_module_name not in sys.modules:
        prompter_stub = types.ModuleType(prompter_module_name)
        prompter_stub.SimplePrompter = ClaudeVertexPrompter
        sys.modules[prompter_module_name] = prompter_stub
    from clever_prover.solver.tools.spec_generator_tool import SpecGeneratorTool

    prompt_root = prover_repo / "src/clever_prover/prompts/baselines"
    system_prompt = prompt_root / "system/FewShotSpecGeneration.md"
    examples_prompt = prompt_root / "examples/FewShotSpecGeneration.md"
    if not system_prompt.is_file() or not examples_prompt.is_file():
        raise FileNotFoundError("CLEVER upstream SpecGen prompt files are missing")

    if not spec_signature:
        raise ValueError("CLEVER generation requires a non-empty specification signature")

    logger = logging.getLogger("clever-upstream-specgen")
    prompter = ClaudeVertexPrompter(str(system_prompt), str(examples_prompt))
    tool = SpecGeneratorTool(simple_prompter=prompter, logger=logger)
    body = tool.solve_intermediate(
        problem_statement=str(task["input"]),
        spec_signature=spec_signature,
        spec_plan=None,
    ).strip()
    if not body:
        raise RuntimeError("CLEVER returned an empty specification")
    output = f"{spec_signature}\n{body}".strip()
    from llm_provider import model_name, provider_metadata_name

    model = model_name()
    metadata = {
        "provider": provider_metadata_name(),
        "model": model,
        "method": method,
        "upstream_commit": prover_revision,
        "expected_upstream_commit": UPSTREAM_COMMIT,
        "system_prompt_sha256": file_sha256(system_prompt),
        "examples_prompt_sha256": file_sha256(examples_prompt),
        "usage": prompter.last_usage,
    }
    metadata.update(extra_metadata or {})
    return {
        "output": output,
        "metadata": metadata,
    }


def run(task: dict[str, Any]) -> dict[str, Any]:
    bench_repo = require_upstream_repo("VCG_CLEVER_REPO", ".external-tools/clever")
    benchmark_revision = require_revision(bench_repo, BENCHMARK_UPSTREAM_COMMIT)
    sys.path.insert(0, str(bench_repo / "src"))
    from clever_bench.benchmark import Benchmark
    from clever_bench.lean_problem import TaskComponent
    from clever_bench.task import ProblemViewTask

    benchmark = Benchmark()
    benchmark.load_all()
    problem = match_upstream_problem(benchmark.problems, task)
    problem_view = ProblemViewTask(
        benchmark=benchmark,
        component=TaskComponent.SPEC_ISOMORPHISM,
        report_dir=bench_repo / ".vcg-unused-reports",
    )
    upstream_problem = problem_view.get_view(problem.problem_id)
    spec_signature = str(upstream_problem.problem_spec_formal_generated or "").strip()
    return run_with_signature(
        task,
        spec_signature=spec_signature,
        method="clever-upstream-few-shot-specgen",
        extra_metadata={"benchmark_upstream_commit": benchmark_revision},
    )


def match_upstream_problem(problems: list[Any], task: dict[str, Any]) -> Any:
    """Match a CLEVER row by signature and public problem statement."""
    source_id = str(task.get("source_id", ""))
    signature_matches = [
        problem
        for problem in problems
        if problem.problem_spec_metadata
        and problem.problem_spec_metadata.function_signature == source_id
    ]
    if len(signature_matches) == 1:
        return signature_matches[0]
    task_input = str(task.get("input", "")).strip()
    prompt_matches = [
        problem
        for problem in signature_matches
        if str(problem.problem_spec_nl or "").strip() == task_input
    ]
    if len(prompt_matches) == 1:
        return prompt_matches[0]
    if not signature_matches:
        raise KeyError(
            f"no upstream CLEVER problem matches signature {source_id!r}"
        )
    raise KeyError(
        f"could not uniquely match CLEVER signature {source_id!r} and public task input; "
        f"signature matches={len(signature_matches)}, prompt matches={len(prompt_matches)}"
    )


def main() -> int:
    try:
        task = read_task(expected_source="amitayusht/clever")
        print(json.dumps(run(task)))
        return 0
    except Exception as exc:
        return emit_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
