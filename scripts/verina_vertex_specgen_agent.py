#!/usr/bin/env python3
"""Run VERINA's exact upstream baseline SpecGen program on Claude Vertex.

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

    try:
        import vertexai  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "VERINA's upstream vertex_ai provider requires "
            "google-cloud-aiplatform>=1.92.0; install it with "
            "`.venv/bin/pip install 'google-cloud-aiplatform>=1.92.0'`"
        ) from exc

    import dspy
    import litellm
    from verina.baseline.generate import dspy_generate_spec
    from verina.benchmark.evaluation_tasks import (
        benchmark_data_to_gen_spec_fewshot_example,
        benchmark_data_to_gen_spec_input,
    )
    from verina.dataset.dataset import load_dataset
    from verina.utils.lm import get_vertex_model

    project, location, model = vertex_config()
    # These are the variables used by VERINA's own LiteLLM setup.
    os.environ["VERTEXAI_PROJECT"] = project
    os.environ["VERTEXAI_LOCATION"] = location
    os.environ["VERTEX_PROJECT_ID"] = project
    os.environ["VERTEX_LOCATION"] = location
    litellm.vertex_project = project
    litellm.vertex_location = location

    dataset = {item.data_id: item for item in load_dataset()}
    source_id = str(task.get("source_id", ""))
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
    max_tokens = int(env("VERINA_VERTEX_MAX_TOKENS", "10000"))
    temperature = float(env("VERINA_VERTEX_TEMPERATURE", "1.0"))
    lm = get_vertex_model(model, max_tokens, temperature)
    dspy.configure(lm=lm)
    generated = await dspy_generate_spec(dspy.Predict, generation_input, demos)
    output = render_upstream_spec(data, generated)
    if not output:
        raise RuntimeError("VERINA returned an empty specification")
    return {
        "output": output,
        "metadata": {
            "provider": "vertex-ai",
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
