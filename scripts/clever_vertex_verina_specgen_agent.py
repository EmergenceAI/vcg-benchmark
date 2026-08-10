#!/usr/bin/env python3
"""Cross-dataset CLEVER generator evaluated on repository VERINA tasks.

The CLEVER prompt files, demonstrations, task formatter, response parser, and
Claude Vertex transport are unchanged. This adapter supplies a CLEVER-shaped
proposition signature derived only from VERINA's public signature metadata.
"""

from __future__ import annotations

import json
from typing import Any

from clever_vertex_specgen_agent import run_with_signature
from upstream_agent_common import emit_error, read_task


ADAPTER_VERSION = "clever-verina-signature-v1"


def verina_clever_signature(task: dict[str, Any]) -> str:
    metadata = task.get("metadata")
    signature = metadata.get("signature") if isinstance(metadata, dict) else None
    if not isinstance(signature, dict):
        raise ValueError("VERINA task is missing signature metadata")
    parameters = signature.get("parameters")
    if not isinstance(parameters, dict):
        raise ValueError("VERINA signature is missing parameters")
    names = parameters.get("param_name")
    types = parameters.get("param_type")
    return_type = signature.get("return_type")
    if (
        not isinstance(names, list)
        or not isinstance(types, list)
        or len(names) != len(types)
        or not all(isinstance(value, str) and value for value in names + types)
        or not isinstance(return_type, str)
        or not return_type
    ):
        raise ValueError("invalid VERINA signature metadata")
    function_type = " → ".join([*types, return_type])
    input_binders = "\n".join(
        f"({name}: {kind})" for name, kind in zip(names, types)
    )
    return (
        "def generated_spec\n"
        "-- function signature\n"
        f"(impl: {function_type})\n"
        "-- inputs\n"
        f"{input_binders} : Prop :="
    )


def run(task: dict[str, Any]) -> dict[str, Any]:
    return run_with_signature(
        task,
        spec_signature=verina_clever_signature(task),
        method="clever-upstream-prompts-on-verina",
        extra_metadata={
            "cross_dataset": True,
            "source_dataset": "sunblaze-ucb/verina",
            "signature_adapter": ADAPTER_VERSION,
        },
    )


def main() -> int:
    try:
        task = read_task(expected_source="sunblaze-ucb/verina")
        print(json.dumps(run(task)))
        return 0
    except Exception as exc:
        return emit_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
