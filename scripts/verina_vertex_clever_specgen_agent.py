#!/usr/bin/env python3
"""Run VERINA's upstream generator on CLEVER public task inputs.

Only the public CLEVER description and function signature are adapted. VERINA's
DSPy generator, demonstrations, output parser, and Lean renderer remain shared
with its native agent.
"""

from __future__ import annotations

import asyncio
import json
import sys
from typing import Any

from upstream_agent_common import emit_error, read_task, require_upstream_repo
from verina_vertex_specgen_agent import UPSTREAM_COMMIT, clever_task_data, run_with_data


ADAPTER_VERSION = "verina-clever-public-signature-v1"


async def run(task: dict[str, Any]) -> dict[str, Any]:
    repo = require_upstream_repo("VCG_VERINA_REPO", ".external-tools/verina")
    sys.path.insert(0, str(repo / "src"))
    data = clever_task_data(task)
    return await run_with_data(
        task,
        data,
        adapter_metadata={
            "method": "verina-upstream-baseline-specgen-on-clever",
            "cross_dataset": True,
            "source_dataset": "amitayusht/clever",
            "signature_adapter": ADAPTER_VERSION,
            "expected_upstream_commit": UPSTREAM_COMMIT,
        },
    )


def main() -> int:
    try:
        task = read_task(expected_source="amitayusht/clever")
        print(json.dumps(asyncio.run(run(task))))
        return 0
    except Exception as exc:
        return emit_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
