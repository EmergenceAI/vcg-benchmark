import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import run_exps


class ExperimentTests(unittest.TestCase):
    def test_selection_and_cross_dataset_adapter(self):
        pairs, skipped = run_exps.plan_pairs(list(run_exps.AGENTS), list(run_exps.SOURCES))
        self.assertEqual(len(pairs), 10)
        self.assertEqual(len(skipped), 0)
        cross = next(p for p in pairs if p['agent'] == 'clever' and p['source'] == 'verina')
        self.assertEqual(cross['script'], 'clever_vertex_verina_specgen_agent.py')
        reverse_cross = next(p for p in pairs if p['agent'] == 'verina' and p['source'] == 'clever')
        self.assertEqual(reverse_cross['script'], 'verina_vertex_clever_specgen_agent.py')
        leanflow = [p for p in pairs if p['agent'] == 'leanflow']
        self.assertEqual({p['source'] for p in leanflow}, {'verina', 'clever'})
        self.assertTrue(all(p['script'] == 'leanflow_specgen_agent.py' for p in leanflow))

    def test_unknown_names_fail(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            run_exps.main(['--agents', 'typo', '--sources', 'verina'])

    def test_runs_generation_then_metrics_with_fixed_pools(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), patch(
            'vcg_benchmark.reports.run_benchmark'
        ) as run, patch('vcg_benchmark.dashboard.write_dashboard') as dashboard:
            args = ['--agents', 'clever,prompted_baseline', '--sources', 'verina,clever',
                    '--sample-cases', '1', '--out-dir', tmp, '--no-progress']
            self.assertEqual(run_exps.main(args), 0)
            self.assertEqual(run.call_count, 8)
            calls = [call.kwargs for call in run.call_args_list]
            self.assertTrue(all(c['generation_only'] for c in calls[:4]))
            self.assertTrue(all(c['metrics_only'] for c in calls[4:]))
            self.assertTrue(all(c['disable_leanscorer'] for c in calls))
            self.assertTrue(all(c['generation_workers'] == 6 for c in calls))
            self.assertEqual(calls[0]['source_datasets'], calls[1]['source_datasets'])
            self.assertTrue((Path(tmp) / 'experiment-plan.json').is_file())
            dashboard.assert_called_once()

    def test_dry_run_does_not_write_or_generate(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), patch(
            'vcg_benchmark.reports.run_benchmark'
        ) as run:
            run_exps.main(['--agents', 'verina', '--sources', 'verina', '--dry-run',
                           '--sample-cases', '1', '--out-dir', tmp])
            run.assert_not_called()
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_defaults_use_all_rows_without_leanscorer(self):
        args = run_exps.build_parser().parse_args([])
        self.assertIsNone(args.sample_cases)
        self.assertEqual(args.sources, ['verina', 'clever'])
        self.assertEqual(args.agents, ['baseline', 'clever', 'verina'])
        self.assertEqual(args.metrics, ['typecheck', 'fast', 'verina', 'beq', 'gted'])
        self.assertFalse(args.allow_permanent_generation_failures)

    def test_all_selection_excludes_leanscorer(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), patch(
            'vcg_benchmark.reports.run_benchmark'
        ) as run, patch('vcg_benchmark.dashboard.write_dashboard'):
            run_exps.main(['--agents', 'baseline', '--sources', 'verina', '--metrics', 'all',
                           '--phase', 'metrics', '--sample-cases', '1', '--out-dir', tmp])
            self.assertNotIn('leanscorer', run.call_args.kwargs['metric_groups'])
            self.assertTrue(run.call_args.kwargs['disable_leanscorer'])

    def test_generation_failure_override_is_forwarded(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), patch(
            'vcg_benchmark.reports.run_benchmark'
        ) as run:
            run_exps.main(['--agents', 'baseline', '--sources', 'verina',
                           '--phase', 'generation', '--sample-cases', '1', '--out-dir', tmp,
                           '--allow-permanent-generation-failures'])
            self.assertTrue(run.call_args.kwargs['allow_permanent_generation_failures'])

    def test_metric_selection_is_forwarded(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), patch(
            'vcg_benchmark.reports.run_benchmark'
        ) as run, patch('vcg_benchmark.dashboard.write_dashboard'):
            run_exps.main(['--agents', 'baseline', '--sources', 'verina',
                           '--metrics', 'typecheck,gted', '--sample-cases', '1',
                           '--out-dir', tmp])
            self.assertEqual(run.call_args.kwargs['metric_groups'], {'typecheck', 'gted'})
            self.assertTrue(run.call_args.kwargs['disable_leanscorer'])

    def test_adding_agent_runs_only_requested_agent_and_keeps_dashboard(self):
        import json
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()), patch(
            'vcg_benchmark.reports.run_benchmark'
        ) as run, patch('vcg_benchmark.dashboard.write_dashboard') as dashboard:
            common = ['--sources', 'verina', '--sample-cases', '1', '--out-dir', tmp]
            run_exps.main(['--agents', 'baseline', *common])
            old = Path(tmp) / 'verina' / 'prompted_baseline'
            old.mkdir(parents=True)
            (old / 'results.jsonl').write_text('')
            run.reset_mock()
            run_exps.main(['--agents', 'clever', *common])
            self.assertEqual(run.call_count, 2)
            self.assertTrue(all(c.kwargs['agent'].name == 'clever' for c in run.call_args_list))
            plan = json.loads((Path(tmp) / 'experiment-plan.json').read_text())
            self.assertEqual({p['agent'] for p in plan['pairs']}, {'prompted_baseline', 'clever'})
            self.assertIn(old, dashboard.call_args.kwargs['result_paths'])

    def test_extension_rejects_changed_rows(self):
        base = {'sample_task_ids': {'verina': ['one']}, 'metrics': ['beq'],
                'pairs': [], 'skipped': []}
        with self.assertRaisesRegex(ValueError, 'different rows'):
            run_exps.merge_plan(base, {**base, 'sample_task_ids': {'verina': ['two']}})

    def test_extension_accepts_legacy_disabled_leanscorer_plan(self):
        metrics = ['typecheck', 'fast', 'verina', 'beq', 'gted']
        base = {'sample_task_ids': {'verina': ['one']}, 'leanscorer': 'disabled',
                'pairs': [], 'skipped': []}
        result = run_exps.merge_plan(base, {**base, 'metrics': metrics})
        self.assertEqual(result['metrics'], metrics)
