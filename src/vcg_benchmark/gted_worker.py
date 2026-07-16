"""Isolated process entry point for the official GTED implementation."""

from __future__ import annotations

from contextlib import redirect_stdout
import json
import sys

from .gted_adapter import _run_gted_library_in_process


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise TypeError("GTED worker input must be an object")
        with redirect_stdout(sys.stderr):
            result = _run_gted_library_in_process(
                str(payload.get("reference", "")),
                str(payload.get("prediction", "")),
            )
        print(json.dumps({"available": result.available, "metrics": result.metrics, "reason": result.reason}))
        return 0
    except Exception as exc:
        print(f"{type(exc).__name__}:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
