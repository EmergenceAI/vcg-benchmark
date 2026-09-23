import json
from pathlib import Path
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from leanflow_metered import install_api_mode_override, install_meter
from leanflow_usage import summarize_usage, summarize_experiment


class UsageTests(unittest.TestCase):
    def test_api_mode_override_changes_resolved_runner_environment(self):
        workflow = SimpleNamespace(
            resolve_workflow_request=lambda *args, **kwargs: SimpleNamespace(child_env={})
        )
        install_api_mode_override(workflow, "codex_responses")
        plan = workflow.resolve_workflow_request("/formalize docs/task.tex")
        self.assertEqual(plan.child_env["LEANFLOW_NATIVE_API_MODE"], "codex_responses")

    def test_api_mode_override_rejects_unknown_transport(self):
        workflow = SimpleNamespace(resolve_workflow_request=lambda: None)
        with self.assertRaisesRegex(ValueError, "VCG_LEANFLOW_API_MODE"):
            install_api_mode_override(workflow, "responses-ish")

    def test_meter_records_each_call_once_and_prices_it(self):
        class Counter:
            def record_usage(self, **kwargs):
                pass
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'usage.jsonl'
            install_meter(Counter, path)
            for _ in range(2):
                Counter().record_usage(prompt_tokens=100000, completion_tokens=10000, total_tokens=110000)
            usage = summarize_usage(path, 'gpt-5.6-sol')
            self.assertEqual(usage['recorded_api_calls'], 2)
            self.assertEqual(usage['total_tokens'], 220000)
            self.assertAlmostEqual(usage['estimated_cost_usd'], 1.2)
            self.assertIsNone(summarize_usage(path, 'unknown')['estimated_cost_usd'])
            folder = Path(tmp) / 'verina' / 'leanflow'
            folder.mkdir(parents=True)
            (folder / 'generation-attempts.jsonl').write_text(
                json.dumps({'status': 'permanent_failure', 'usage': usage}) + '\n' +
                json.dumps({'status': 'success'}) + '\n')
            total = summarize_experiment(Path(tmp))
            self.assertEqual(total['attempts_without_usage'], 1)
            self.assertAlmostEqual(total['estimated_recorded_cost_usd'], 1.2)

    def test_absent_usage_is_not_zero_cost(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(summarize_usage(Path(tmp) / 'missing', 'gpt-5.6')['available'])
            self.assertIsNone(summarize_experiment(Path(tmp))['estimated_recorded_cost_usd'])
