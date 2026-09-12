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
from types import SimpleNamespace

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


async def run_with_data(
    task: dict[str, object], data: object, *, adapter_metadata: dict[str, object] | None = None
) -> dict[str, object]:
    """Run VERINA's unchanged DSPy generator on a native or adapted task record."""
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

    dataset = {}
    for name in FEWSHOT_IDS:
        directory = LEAN_VERINA_PATH / name
        if (directory / "task.json").is_file():
            item = load_benchmark_data_from_task_file(directory, directory / "task.json")
            dataset[item.data_id] = item
    missing = [name for name in FEWSHOT_IDS if name not in dataset]
    if missing:
        raise KeyError(f"VERINA upstream few-shot examples missing: {missing}")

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
    metadata = {
        "api": "responses" if provider == "openai" else "vertex-messages",
        "reasoning_effort": (
            env("OPENAI_REASONING_EFFORT", "medium") if provider == "openai" else None
        ),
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
    }
    metadata.update(adapter_metadata or {})
    return {
        "output": output,
        "provider_response": getattr(lm, "provider_calls", None),
        "metadata": metadata,
    }


async def run(task: dict[str, object]) -> dict[str, object]:
    """Native VERINA path: load its canonical public task record."""
    from pathlib import Path
    repo = require_upstream_repo("VCG_VERINA_REPO", ".external-tools/verina")
    require_revision(repo, UPSTREAM_COMMIT)
    sys.path.insert(0, str(repo / "src"))
    from verina.dataset.dataset import LEAN_VERINA_PATH, load_benchmark_data_from_task_file

    source_id = str(task.get("source_id", ""))
    if Path(source_id).name != source_id or not source_id.startswith("verina_"):
        raise ValueError("invalid VERINA source_id")
    directory = LEAN_VERINA_PATH / source_id
    if not (directory / "task.json").is_file():
        raise KeyError(f"VERINA source_id not found upstream: {source_id!r}")
    data = load_benchmark_data_from_task_file(directory, directory / "task.json")
    return await run_with_data(task, data)


def clever_task_data(task: dict[str, object]) -> object:
    """Build the public VERINA input shape from CLEVER's public prompt/signature."""
    from verina.dataset.schema import Parameter, Signature

    metadata = task.get("metadata")
    raw_signature = metadata.get("function_signature") if isinstance(metadata, dict) else None
    if not isinstance(raw_signature, str):
        raise ValueError("CLEVER task is missing its public function_signature")
    name, parsed_parameters, return_type = parse_clever_signature(raw_signature)
    parameters = [
        Parameter(param_name=param, param_type=clever_type_to_lean(typ))
        for param, typ in parsed_parameters
    ]
    signature = Signature(
        name=name, parameters=parameters, return_type=clever_type_to_lean(return_type)
    )
    description = str(task.get("input", ""))
    if description.startswith(raw_signature):
        description = description[len(raw_signature):].strip()
    if not description:
        raise ValueError("CLEVER task has no public problem description")
    # These are exactly the fields consumed by VERINA's upstream input builder
    # and Lean renderer. No CLEVER references, tests, or generated spec are read.
    return SimpleNamespace(
        data_id=str(task.get("source_id", "clever-adapted")),
        description=description,
        signature=signature,
        lean_data=SimpleNamespace(task_imports="", task_aux=""),
        spec_desc=None,
    )


def parse_clever_signature(raw_signature: str) -> tuple[str, list[tuple[str, str]], str]:
    """Parse the benchmark's current ``def f(x : T) -> U`` public signature form."""
    import re

    match = re.fullmatch(
        r"\s*def\s+([A-Za-z_][\w']*)\s*\((.*)\)\s*->\s*(.+?)\s*",
        raw_signature,
    )
    if not match:
        raise ValueError(f"unsupported CLEVER function signature: {raw_signature!r}")
    name, raw_parameters, return_type = match.groups()

    def split_parameters(value: str) -> list[str]:
        items, start, depth = [], 0, 0
        for index, char in enumerate(value):
            if char in "([{":
                depth += 1
            elif char in ")]}":
                depth -= 1
                if depth < 0:
                    raise ValueError(f"unbalanced CLEVER signature: {raw_signature!r}")
            elif char == "," and depth == 0:
                items.append(value[start:index].strip())
                start = index + 1
        if depth != 0:
            raise ValueError(f"unbalanced CLEVER signature: {raw_signature!r}")
        if value[start:].strip():
            items.append(value[start:].strip())
        return items

    parameters = []
    for item in split_parameters(raw_parameters):
        pieces = item.split(":", 1)
        if len(pieces) != 2 or not all(part.strip() for part in pieces):
            raise ValueError(f"unsupported CLEVER parameter: {item!r}")
        parameters.append((pieces[0].strip(), pieces[1].strip()))
    return name, parameters, return_type.strip()


def clever_type_to_lean(type_name: str) -> str:
    """Translate common Python-style CLEVER annotations to Lean type syntax."""
    aliases = {
        "int": "Int",
        "float": "Float",
        "bool": "Bool",
        "str": "String",
        "none": "Unit",
        "None": "Unit",
    }
    value = type_name.strip()
    if value in aliases:
        return aliases[value]
    # Preserve common already-Lean type forms (e.g. List Nat, String, Nat × Nat).
    if "[" not in value or not value.endswith("]"):
        return value
    base, raw_arguments = value.split("[", 1)
    arguments = parse_type_arguments(raw_arguments[:-1])
    converted = [clever_type_to_lean(argument) for argument in arguments]
    normalized_base = base.strip().lower()
    if normalized_base in {"list", "typing.list"} and len(converted) == 1:
        return f"List {converted[0]}"
    if normalized_base in {"optional", "typing.optional"} and len(converted) == 1:
        return f"Option {converted[0]}"
    if normalized_base in {"tuple", "typing.tuple"} and len(converted) >= 2:
        return " × ".join(converted)
    # Unknown constructors are preserved while recursively normalizing arguments.
    return f"{base.strip()} {' '.join(converted)}".strip()


def parse_type_arguments(value: str) -> list[str]:
    items, start, depth = [], 0, 0
    for index, char in enumerate(value):
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
            if depth < 0:
                raise ValueError(f"unbalanced CLEVER type: {value!r}")
        elif char == "," and depth == 0:
            items.append(value[start:index].strip())
            start = index + 1
    if depth != 0:
        raise ValueError(f"unbalanced CLEVER type: {value!r}")
    items.append(value[start:].strip())
    if not all(items):
        raise ValueError(f"invalid CLEVER type arguments: {value!r}")
    return items


def main() -> int:
    try:
        task = read_task(expected_source="sunblaze-ucb/verina")
        print(json.dumps(asyncio.run(run(task))))
        return 0
    except Exception as exc:
        return emit_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
