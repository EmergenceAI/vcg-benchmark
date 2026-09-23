import subprocess
import unittest
from unittest.mock import patch

from vcg_benchmark.agents import SubprocessAgent
from vcg_benchmark.tasks import AgentTask


class AgentTimeoutTests(unittest.TestCase):
    @patch('vcg_benchmark.agents.subprocess.run', side_effect=subprocess.TimeoutExpired('agent', 1))
    def test_timeout_is_an_agent_failure_instead_of_a_runner_crash(self, run):
        task = AgentTask(task_id='one', input='Return x', language='lean4', stage='specgen',
                         source_dataset='synthetic', source_id='one')
        output = SubprocessAgent(['agent'], timeout_sec=1).run(task)
        self.assertEqual(output.output, '')
        self.assertIn('timed out', output.error)
