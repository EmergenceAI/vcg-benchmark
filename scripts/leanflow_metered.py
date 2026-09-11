"""Run LeanFlow while durably recording its native agent usage events."""
import json
import os
from pathlib import Path
import runpy
import sys
import threading


def install_meter(accounting_class, path):
    original = accounting_class.record_usage
    lock = threading.Lock()

    def record(self, **usage):
        original(self, **usage)
        with lock, Path(path).open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(usage) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

    accounting_class.record_usage = record


if __name__ == "__main__":
    from agent.accounting.token_accounting import TokenAccounter
    install_meter(TokenAccounter, os.environ["VCG_LEANFLOW_USAGE_PATH"])
    module = sys.argv.pop(1)
    runpy.run_module(module, run_name="__main__")
