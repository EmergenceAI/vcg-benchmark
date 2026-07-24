"""Persistent JSON-lines GTED worker used by batched Lean evaluation."""

from __future__ import annotations

from contextlib import redirect_stdout
import json
import sys

from .gted_adapter import GTEDBatchScorer


def main() -> int:
    with redirect_stdout(sys.stderr):
        scorer = GTEDBatchScorer()
        scorer.__enter__()
    try:
        for line in sys.stdin:
            try:
                payload = json.loads(line)
                pairs = [
                    (str(item["reference"]), str(item["prediction"]))
                    for item in payload.get("items", [])
                ]
                with redirect_stdout(sys.stderr):
                    results = scorer.score_many(pairs)
                response = {
                    "results": [
                        {
                            "available": result.available,
                            "metrics": result.metrics,
                            "reason": result.reason,
                        }
                        for result in results
                    ]
                }
            except Exception as exc:
                response = {"error": f"{type(exc).__name__}:{exc}"}
            print(json.dumps(response), flush=True)
    finally:
        with redirect_stdout(sys.stderr):
            scorer.__exit__(None, None, None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
