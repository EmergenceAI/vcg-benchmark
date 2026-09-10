#!/usr/bin/env python3
"""Run VERINA's upstream SpecGen program on OpenAI Responses or Claude Vertex.

The wrapper changes no prompt, demonstration, structured-output signature,
cleaner, or Lean renderer.  It only selects the upstream Vertex provider and
adapts one VCG JSON task to VERINA's public dataset record.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys

from upstream_agent_common import (
    emit_error,
    env,
    read_task,
    require_upstream_repo,
    require_revision,
    vertex_config,
)


UPSTREAM_COMMIT = "d12090a87619cbfcc43b83a8cb08f6deda1ecea8"
FEWSHOT_IDS = ("verina_basic_15", "verina_basic_44")


def render_upstream_spec(data: object, generated: object) -> str:
    """Render with VERINA's own LeanGenerationTaskTemplate implementation."""
    from verina.dataset.template import LeanGenerationTaskTemplate

    template = LeanGenerationTaskTemplate(data.signature)
    parts = []
    if data.lean_data.task_imports.strip():
        parts.append(template.render_imports(data.lean_data.task_imports, "task"))
    if generated.imports.strip():
        parts.append(template.render_imports(generated.imports, "solution"))
    if data.lean_data.task_aux.strip():
        parts.append(template.render_aux(data.lean_data.task_aux, "task"))
    if generated.precond_aux.strip():
        parts.append(template.render_aux(generated.precond_aux, "precond"))
    parts.append(template.render_precond(generated.precond))
    if generated.postcond_aux.strip():
        parts.append(template.render_aux(generated.postcond_aux, "postcond"))
    parts.append(template.render_postcond(generated.postcond))
    return "\n".join(parts).strip()


async def run(task: dict[str, object]) -> dict[str, object]:
    repo = require_upstream_repo("VCG_VERINA_REPO", ".external-tools/verina")
    revision = require_revision(repo, UPSTREAM_COMMIT)
    sys.path.insert(0, str(repo / "src"))

    import dspy
    import litellm
    from verina.baseline.generate import dspy_generate_spec
    from verina.benchmark.evaluation_tasks import (
        benchmark_data_to_gen_spec_fewshot_example,
        benchmark_data_to_gen_spec_input,
    )
    from verina.dataset.dataset import LEAN_VERINA_PATH, load_benchmark_data_from_task_file
    from verina.utils.lm import get_vertex_model

    from llm_provider import model_name, openai_api_key, provider_metadata_name, provider_name

    provider = provider_name()
    model = model_name()
    if provider == "openai":
        os.environ["OPENAI_API_KEY"] = openai_api_key()
    else:
        try:
            import vertexai  # noqa: F401
        except ImportError as exc:
            raise RuntimeError(
                "VERINA's upstream vertex_ai provider requires "
                "google-cloud-aiplatform>=1.92.0"
            ) from exc
        project, location, _ = vertex_config()
        # These are the variables used by VERINA's own LiteLLM setup.
        os.environ["VERTEXAI_PROJECT"] = project
        os.environ["VERTEXAI_LOCATION"] = location
        os.environ["VERTEX_PROJECT_ID"] = project
        os.environ["VERTEX_LOCATION"] = location
        litellm.vertex_project = project
        litellm.vertex_location = location

    source_id = str(task.get("source_id", ""))
    from pathlib import Path
    if Path(source_id).name != source_id or not source_id.startswith("verina_"):
        raise ValueError("invalid VERINA source_id")
    dataset = {}
    for name in dict.fromkeys((source_id, *FEWSHOT_IDS)):
        directory = LEAN_VERINA_PATH / name
        if (directory / "task.json").is_file():
            item = load_benchmark_data_from_task_file(directory, directory / "task.json")
            dataset[item.data_id] = item
    if source_id not in dataset:
        raise KeyError(f"VERINA source_id not found upstream: {source_id!r}")
    missing = [name for name in FEWSHOT_IDS if name not in dataset]
    if missing:
        raise KeyError(f"VERINA upstream few-shot examples missing: {missing}")

    data = dataset[source_id]
    generation_input = benchmark_data_to_gen_spec_input(
        data, with_spec_desc=False, with_ref_code=False
    )
    demos = [
        benchmark_data_to_gen_spec_fewshot_example(dataset[name])
        for name in FEWSHOT_IDS
    ]
    max_tokens = int(task.get("generation_max_tokens") or env("VERINA_MAX_OUTPUT_TOKENS", env("VERINA_VERTEX_MAX_TOKENS", "10000")))
    temperature = float(env("VERINA_TEMPERATURE", env("VERINA_VERTEX_TEMPERATURE", "1.0")))
    if provider == "openai":
        from dspy_openai_responses import OpenAIResponsesLM
        lm = OpenAIResponsesLM(max_tokens=max_tokens, temperature=temperature)
    else:
        lm = get_vertex_model(model, max_tokens, temperature)
    dspy.configure(lm=lm)
    generated = await dspy_generate_spec(dspy.Predict, generation_input, demos)
    output = render_upstream_spec(data, generated)
    if not output:
        raise RuntimeError("VERINA returned an empty specification")
    return {
        "output": output,
        "provider_response": getattr(lm, "provider_calls", None),
        "metadata": {
            "api": "responses" if provider == "openai" else "vertex-messages",
            "reasoning_effort": env("OPENAI_REASONING_EFFORT", "medium") if provider == "openai" else None,
            "max_output_tokens": max_tokens,
            "provider": provider_metadata_name(),
            "model": model,
            "method": "verina-upstream-baseline-specgen",
            "upstream_commit": revision,
            "expected_upstream_commit": UPSTREAM_COMMIT,
            "fewshot_example_names": list(FEWSHOT_IDS),
            "with_spec_desc": False,
            "with_ref_code": False,
            "dspy_module": "Predict",
        },
    }


def main() -> int:
    try:
        task = read_task(expected_source="sunblaze-ucb/verina")
        print(json.dumps(asyncio.run(run(task))))
        return 0
    except Exception as exc:
        return emit_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
