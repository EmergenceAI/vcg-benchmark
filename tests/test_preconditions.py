from types import SimpleNamespace
import os
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from test_lean_fast_metrics import verina_task
from vcg_benchmark.metrics.lean.preconditions import evaluate_precondition_recall


def result(ok, message=""):
    return SimpleNamespace(compile_ok=ok, exit_code=0 if ok else 1,
                           skipped_reason="session unavailable",
                           diagnostics=[SimpleNamespace(message=message)] if message else [])


class PreconditionTests(unittest.TestCase):
    def test_unrelated_dataset_is_not_assumed_to_use_verina_pairs(self):
        task = verina_task()
        task = replace(task, agent_task=replace(task.agent_task, source_dataset="other"))
        value, detail = evaluate_precondition_recall(
            task, 'True\n\nTrue', lean_workspace=Path('.'), timeout_sec=1
        )
        self.assertIsNone(value)
        self.assertEqual(detail['reason'], 'unsupported_precondition_dataset')

    @patch('vcg_benchmark.metrics.lean.preconditions.analyze_lean')
    def test_harness_preserves_multiline_precondition_and_unfolds_decidability(self, run):
        def inspect_source(source, **kwargs):
            self.assertIn('  x > 0 ∧\n    x < 3', source)
            self.assertIn('by dsimp [candidatePre]; vcg_decidable', source)
            self.assertNotIn('result', source)
            return result(True, '"VCG_PRE:true"')
        run.side_effect = inspect_source
        self.assertEqual(self.evaluate('x > 0 ∧\r\n  x < 3\r\n\r\nresult == 2')[0], 1)

    def evaluate(self, prediction):
        return evaluate_precondition_recall(
            verina_task(), prediction, lean_workspace=Path('.'), timeout_sec=1
        )

    def test_missing_precondition_is_unknown(self):
        value, detail = self.evaluate('result == x + 1')
        self.assertIsNone(value)
        self.assertFalse(detail['available'])

    @patch('vcg_benchmark.metrics.lean.preconditions.analyze_lean')
    def test_excluded_required_input_is_reported(self, run):
        run.return_value = result(True, '"VCG_PRE:false"')
        value, detail = self.evaluate('False\n\nresult == x + 1')
        self.assertEqual(value, 0)
        self.assertEqual(detail['raw']['rejected_input_indices'], [0])
        run.return_value = result(True, '"VCG_PRE:true"')
        self.assertEqual(self.evaluate('True\n\nresult == x + 1')[0], 1)

    @patch('vcg_benchmark.metrics.lean.preconditions.analyze_lean')
    def test_errors_and_missing_output_do_not_become_counterexamples(self, run):
        for code, output in [(1, '"VCG_PRE:false"\n'), (0, '')]:
            run.return_value = result(code == 0, output)
            self.assertIsNone(self.evaluate('True\n\nTrue')[0])
        run.return_value = result(None)
        self.assertIsNone(self.evaluate('True\n\nTrue')[0])


@unittest.skipUnless(os.environ.get('VCG_TEST_LEAN_WORKSPACE'), 'requires a real Lean/Mathlib workspace')
class PreconditionRuntimeTests(unittest.TestCase):
    """Opt-in compiler tests; no subprocess or compiler output is mocked."""

    def test_real_lean_distinguishes_required_input_acceptance(self):
        workspace = Path(os.environ['VCG_TEST_LEAN_WORKSPACE'])
        for precondition, expected in [('True', 1.0), ('False', 0.0), ('x > 1', 0.0), ('x ≥ 1', 1.0)]:
            with self.subTest(precondition=precondition):
                value, detail = evaluate_precondition_recall(
                    verina_task(), precondition + '\n\nresult == x + 1',
                    lean_workspace=workspace, timeout_sec=60,
                )
                self.assertEqual(value, expected, detail)
                self.assertTrue(detail['available'])
