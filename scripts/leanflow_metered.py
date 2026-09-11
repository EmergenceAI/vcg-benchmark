"""Run LeanFlow with benchmark transport adaptation and durable usage events."""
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


def install_api_mode_override(workflow_module, api_mode):
    """Force the resolved native runner onto a benchmark-selected API mode."""
    if not api_mode:
        return
    if api_mode not in {"chat_completions", "codex_responses"}:
        raise ValueError(
            "VCG_LEANFLOW_API_MODE must be 'chat_completions' or 'codex_responses'"
        )
    original = workflow_module.resolve_workflow_request

    def resolve(*args, **kwargs):
        plan = original(*args, **kwargs)
        # NativeLaunchPlan is frozen, but its child environment is deliberately
        # a launch-local mutable mapping assembled for the runner subprocess.
        plan.child_env["LEANFLOW_NATIVE_API_MODE"] = api_mode
        return plan

    workflow_module.resolve_workflow_request = resolve


if __name__ == "__main__":
    from agent.accounting.token_accounting import TokenAccounter
    import leanflow_cli.workflow as workflow_module

    install_meter(TokenAccounter, os.environ["VCG_LEANFLOW_USAGE_PATH"])
    install_api_mode_override(
        workflow_module,
        os.environ.get("VCG_LEANFLOW_API_MODE", ""),
    )
    module = sys.argv.pop(1)
    runpy.run_module(module, run_name="__main__")
