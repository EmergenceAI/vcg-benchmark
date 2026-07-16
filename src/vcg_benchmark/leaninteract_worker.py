"""Isolated process entry point for LeanInteract BEq+."""

from __future__ import annotations

from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

from .leaninteract_adapter import _run_leaninteract_beq_plus_in_process


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise TypeError("BEq+ worker input must be an object")
        workspace = payload.get("lean_workspace")
        with redirect_stdout(sys.stderr):
            result = _run_leaninteract_beq_plus_in_process(
                str(payload.get("reference", "")),
                str(payload.get("prediction", "")),
                timeout_sec=float(payload.get("timeout_sec", 30)),
                lean_workspace=Path(str(workspace)) if workspace else None,
            )
        print(json.dumps({"available": result.available, "metrics": result.metrics, "reason": result.reason}))
        return 0
    except Exception as exc:
        print(f"{type(exc).__name__}:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
