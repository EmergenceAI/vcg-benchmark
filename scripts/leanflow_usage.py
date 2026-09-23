"""Summarize recorded native LeanFlow usage; never assume missing usage is zero."""
import json
from pathlib import Path


def summarize_usage(path: Path, model: str) -> dict:
    records = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue  # A killed child may leave a partial last record.
    if not records:
        return {"available": False, "reason": "no_recorded_native_usage"}
    inputs = sum(r["prompt_tokens"] for r in records)
    outputs = sum(r["completion_tokens"] for r in records)
    reported = [r.get("reported_cost_usd") for r in records]
    # Standard Sol rates, verified 2026-09-11. No assumed pricing for other models.
    rates = (4.0, 20.0) if model in {"gpt-5.6", "gpt-5.6-sol"} else None
    estimate = (inputs * rates[0] + outputs * rates[1]) / 1_000_000 if rates else None
    return {
        "available": True, "input_tokens": inputs, "output_tokens": outputs,
        "total_tokens": inputs + outputs, "recorded_api_calls": len(records),
        "estimated_cost_usd": estimate,
        "reported_cost_usd": sum(reported) if all(v is not None for v in reported) else None,
        "pricing": {"input_usd_per_million": rates[0], "output_usd_per_million": rates[1]} if rates else None,
        "scope": "native agent usage events only; helper calls and missing provider usage may be absent",
        "cost_basis": "standard uncached rates; excludes cache discounts and tier/long-context adjustments",
    }


def summarize_experiment(root: Path) -> dict:
    usage = []
    missing = 0
    for path in root.rglob("generation-attempts.jsonl"):
        if path.parent.name != "leanflow":
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            record = row.get("usage")
            if isinstance(record, dict) and record.get("available"):
                usage.append(record)
            else:
                missing += 1
    return {
        "recorded_attempts": len(usage), "attempts_without_usage": missing,
        "recorded_input_tokens": sum(r["input_tokens"] for r in usage),
        "recorded_output_tokens": sum(r["output_tokens"] for r in usage),
        "estimated_recorded_cost_usd": sum(r["estimated_cost_usd"] for r in usage)
        if usage and all(r.get("estimated_cost_usd") is not None for r in usage) else None,
        "scope": "recorded native usage across all attempts, including failures; not a complete billing total",
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize_experiment(args.run_dir), indent=2))
