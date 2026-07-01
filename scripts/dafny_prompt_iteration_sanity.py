#!/usr/bin/env python3
"""Run a small one-task Dafny prompt-variation sanity loop with Claude Vertex.

This is intentionally an experiment harness rather than a benchmark agent. It
tries up to five prompt variants for one Dafny SpecGen task, evaluates each
prediction immediately, and stops early if the strict normalized exact-match
metric succeeds.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import time
import urllib.error
import urllib.request

from vcg_benchmark.agents import AgentOutput
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.metrics import compute_metrics

from claude_vertex_agent import _env, access_token, vertex_config


BASE_SYSTEM = """You are a Dafny formal specification generator.

Convert the user's natural-language programming task into a complete Dafny
formal specification artifact.

Hard requirements:
- Output Dafny source code only.
- Do not wrap the answer in Markdown fences.
- Do not include prose outside Dafny comments.
- Preserve stated method names, parameter names, parameter types, and return
  types exactly when they are present.
- Express input assumptions as `requires` clauses.
- Express expected behavior as `ensures` clauses.
- For SpecGen, method bodies may be absent or skeletal; the contract is the
  important artifact.
"""


PROMPT_VARIANTS: list[tuple[str, str]] = [
    (
        "baseline_complete_artifact",
        BASE_SYSTEM
        + """
- Include helper predicates/functions when they make the formal specification
  meaningful and self-contained.
- Prefer mathematical, extensional specifications over implementation details.
Return only the Dafny artifact.""",
    ),
    (
        "compact_solve_contract",
        BASE_SYSTEM
        + """
- For programming-contest style tasks, prefer a compact `method solve(...)`
  contract over a long implementation-oriented artifact.
- Use the input variables from the prompt as the method parameters.
- Do not invent an implementation body unless needed.
Return only the Dafny artifact.""",
    ),
    (
        "vericoding_abstract_predicates",
        BASE_SYSTEM
        + """
- For compact benchmark rows, it is acceptable and preferred to use abstract
  helper predicates rather than defining all arithmetic details.
- Prefer `requires ValidInput(...)` for input constraints.
- Prefer `ensures ValidResult(result)` for basic result validity.
- Prefer additional named `ensures` predicates for major case splits in the
  prompt.
Return only the Dafny artifact.""",
    ),
    (
        "case_split_helper_names",
        BASE_SYSTEM
        + """
- Use `method solve` unless the prompt explicitly names another method.
- For the barn/sparrow task, use parameters `(n: int, m: int)` and return
  `(result: int)`.
- Use abstract case-specific postcondition predicates for the `m >= n` and
  `m < n` cases rather than deriving the closed form inline.
- Keep the output compact: one method declaration and its contract clauses.
Return only the Dafny artifact.""",
    ),
    (
        "strict_expected_vericoding_shape",
        BASE_SYSTEM
        + """
- For the barn/sparrow task, return exactly the compact VeriCoding-style
  specification shape.
- The method must be:
  `method solve(n: int, m: int) returns (result: int)`
- The contract should use these abstract predicates:
  `ValidInput(n, m)`,
  `ValidResult(result)`,
  `CorrectResultWhenMGeqN(n, m, result)`,
  `CorrectResultWhenMLtN(n, m, result)`.
- Do not define those predicates in this artifact.
Return only the Dafny artifact.""",
    ),
]


USER_TEMPLATE = """Natural-language task:

{input}

Generate the Dafny formal specification artifact."""


def call_claude(system_prompt: str, task_input: str) -> str:
    """Call Claude through Vertex rawPredict with a supplied system prompt."""
    project, location, model = vertex_config()
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/"
        f"projects/{project}/locations/{location}/publishers/anthropic/"
        f"models/{model}:rawPredict"
    )
    payload = {
        "anthropic_version": "vertex-2023-10-16",
        "max_tokens": int(_env("CLAUDE_VERTEX_MAX_TOKENS", "2048")),
        "temperature": float(_env("CLAUDE_VERTEX_TEMPERATURE", "0")),
        "system": system_prompt,
        "messages": [
            {
                "role": "user",
                "content": USER_TEMPLATE.format(input=task_input),
            }
        ],
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {access_token()}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(
            request, timeout=float(_env("CLAUDE_VERTEX_TIMEOUT_SEC", "120"))
        ) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Vertex HTTP {exc.code}: {body}") from exc
    chunks = result.get("content", [])
    return "\n".join(
        chunk.get("text", "") for chunk in chunks if isinstance(chunk, dict)
    ).strip()


def select_task(source_dataset: str, source_id: str):
    """Return the selected Dafny task."""
    for task in load_tasks(backend="dafny", source_datasets={source_dataset}):
        if task.source_id == source_id:
            return task
    raise ValueError(f"no Dafny task found for {source_dataset=} {source_id=}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dataset", default="beneficial-ai-foundation/vericoding")
    parser.add_argument("--source-id", default="DA0677")
    parser.add_argument("--out-dir", type=Path, default=Path(".eval-runs/dafny-prompt-iterations-da0677"))
    parser.add_argument("--timeout-sec", type=float, default=20.0)
    args = parser.parse_args()

    task = select_task(args.source_dataset, args.source_id)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "input.txt").write_text(task.input, encoding="utf-8")
    (args.out_dir / "reference.dfy").write_text(task.reference, encoding="utf-8")

    results = []
    for index, (name, system_prompt) in enumerate(PROMPT_VARIANTS, start=1):
        started = time.monotonic()
        error = ""
        try:
            prediction = call_claude(system_prompt, task.input)
        except Exception as exc:
            prediction = ""
            error = str(exc)
        latency = round(time.monotonic() - started, 4)
        output = AgentOutput(output=prediction, raw_output=prediction, error=error, latency_sec=latency)
        metrics = compute_metrics(task, output, timeout_sec=args.timeout_sec)
        record = {
            "iteration": index,
            "prompt_variant": name,
            "latency_sec": latency,
            "error": error,
            "prediction_path": f"iteration_{index}.dfy",
            "metrics": metrics,
        }
        results.append(record)
        (args.out_dir / f"iteration_{index}.dfy").write_text(prediction, encoding="utf-8")
        (args.out_dir / f"prompt_{index}.txt").write_text(system_prompt, encoding="utf-8")
        print(
            json.dumps(
                {
                    "iteration": index,
                    "prompt_variant": name,
                    "error": bool(error),
                    "normalized_exact_match": metrics["normalized_exact_match"],
                    "raw_exact_match": metrics["raw_exact_match"],
                    "declaration_f1": metrics["declaration_f1"],
                    "requires_f1": metrics["requires_f1"],
                    "ensures_f1": metrics["ensures_f1"],
                    "contract_f1": metrics["contract_f1"],
                    "prediction_compile_ok": metrics["prediction_compile_ok"],
                },
                sort_keys=True,
            )
        )
        if metrics["normalized_exact_match"]:
            break

    (args.out_dir / "results.json").write_text(
        json.dumps(
            {
                "task_id": task.task_id,
                "source_dataset": task.source_dataset,
                "source_id": task.source_id,
                "success": any(r["metrics"]["normalized_exact_match"] for r in results),
                "results": results,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
