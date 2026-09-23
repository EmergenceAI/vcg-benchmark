"""Replay saved generations on any prepared host; credentials come from the environment."""
import argparse
import json
import os
from pathlib import Path
import platform
import runpy
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vcg_benchmark.runtime import configure_local_runtime


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--generation-source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=20260909)
    args = parser.parse_args()
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        parser.error("export OPENAI_API_KEY before running model-based metrics")
    configure_local_runtime(ROOT)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    (out / "runtime-provenance.json").write_text(json.dumps({
        "platform": platform.platform(), "python": sys.version,
        "credential_source": "OPENAI_API_KEY", "credential_present": True,
    }, indent=2) + "\n", encoding="utf-8")
    sys.argv = ["run_random_specgen.py", "--metrics-only", "--generation-source",
                str(args.generation_source.resolve()), "--out", str(out), "--seed", str(args.seed)]
    runpy.run_path(str(ROOT / "scripts/run_random_specgen.py"), run_name="__main__")


if __name__ == "__main__":
    main()
