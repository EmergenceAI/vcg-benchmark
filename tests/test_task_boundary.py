from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from vcg_benchmark.agents import AgentOutput, SubprocessAgent
from vcg_benchmark.batch_runner import _generate_with_retries, _generation_identity, _load_generation_cache
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.source_normalization import normalize_task
from vcg_benchmark.tasks import AgentTask, EvalTask, task_from_row


def private_task() -> EvalTask:
    return EvalTask.from_fields(
        task_id="example", input="Return x plus one.", language="lean4",
        stage="specgen", backend="lean", source_dataset="sunblaze-ucb/verina",
        source_id="example", source_split="test", task_family_id="family",
        license="mit", reference="PRIVATE_REFERENCE",
        metadata={
            "signature": {
                "name": "increment", "return_type": "Nat",
                "parameters": {"param_name": ["x"], "param_type": ["Nat"],
                               "answer": "PRIVATE_NESTED"},
                "reference": "PRIVATE_SIGNATURE",
            },
            "tests": {"expected": "PRIVATE_TEST"},
            "reject_inputs": "PRIVATE_REJECT",
            "unknown_future_field": "PRIVATE_UNKNOWN",
            "_generation_max_tokens": "PRIVATE_CONTROL",
        },
    )


class TaskBoundaryTests(unittest.TestCase):
    def test_composition_preserves_private_data_without_exposing_it(self):
        task = private_task()
        self.assertIsInstance(task.agent_task, AgentTask)
        self.assertIn("PRIVATE_REFERENCE", json.dumps(task.to_json()))
        self.assertIn("PRIVATE_TEST", json.dumps(task.metadata))
        public = task.agent_task.to_json()
        self.assertNotIn("PRIVATE_", json.dumps(public))
        self.assertFalse({"reference", "output", "license", "source_split", "task_family_id"} & public.keys())
        self.assertEqual(public["metadata"], {"signature": {
            "name": "increment", "return_type": "Nat",
            "parameters": {"param_name": ["x"], "param_type": ["Nat"]},
        }})
        task.metadata["signature"]["parameters"]["param_name"][0] = "PRIVATE_MUTATION"
        self.assertEqual(task.agent_task.metadata["signature"]["parameters"]["param_name"], ["x"])

    def test_subprocess_receives_only_public_payload(self):
        # Echoing stdin tests the actual wire payload, not only the serializer.
        agent = SubprocessAgent([sys.executable, "-c",
            "import json,sys; print(json.dumps({'output': sys.stdin.read()}))"])
        output = agent.run(private_task().agent_task)
        self.assertFalse(output.error)
        self.assertNotIn("PRIVATE_", output.output)
        self.assertEqual(json.loads(output.output)["input"], "Return x plus one.")
        with self.assertRaisesRegex(TypeError, "requires AgentTask"):
            agent.run(private_task())

    def test_all_bundled_rows_keep_evaluation_metadata_private(self):
        forbidden = {"tests", "test_cases", "test_cases_lean", "reject_inputs",
                     "reference", "output", "qa_score", "qa_issue", "source_notes"}
        for backend, stage in (("lean", "specgen"), ("dafny", "specgen"), ("lean", "proofgen")):
            for task in load_tasks(backend=backend, stage=stage):
                public = task.agent_task.to_json()
                self.assertFalse(forbidden & public.keys(), task.task_id)
                self.assertFalse(forbidden & public["metadata"].keys(), task.task_id)
                self.assertEqual(public["input"], task.input)

    def test_unknown_source_defaults_to_no_metadata(self):
        agent = replace(private_task().agent_task, source_dataset="new/source",
                        metadata={"signature": "PRIVATE", "tests": "PRIVATE"})
        self.assertEqual(agent.metadata, {})

    def test_normalizer_cannot_reintroduce_private_metadata(self):
        task = private_task()
        payload = {**task.agent_task.to_json(), "metadata": task.metadata}
        self.assertNotIn("PRIVATE_", json.dumps(normalize_task(payload).to_json()))
        payload.update(source_dataset="amitayusht/clever", metadata={
            "function_signature": "def f(x: int) -> int:",
            "test_cases": '[{"answer": "PRIVATE_TEST"}]',
        })
        self.assertNotIn("PRIVATE_", json.dumps(normalize_task(payload).to_json()))

    def test_batch_retry_passes_agent_task_and_runner_owned_budget(self):
        received = []
        class Agent:
            def run(self, task):
                received.append(task)
                return AgentOutput(output="def p := True")
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict("os.environ", {"OPENAI_MAX_OUTPUT_TOKENS": "1234"}):
                _generate_with_retries(Agent(), private_task(), Path(tmp) / "attempts.jsonl")
        self.assertIsInstance(received[0], AgentTask)
        self.assertEqual(received[0].generation_max_tokens, 1234)
        self.assertNotIn("PRIVATE_", json.dumps(received[0].to_json()))

    def test_sequential_runner_keeps_private_task_for_metrics(self):
        from vcg_benchmark.reports import run_benchmark
        received = []
        class Agent:
            name = "boundary-test"
            version = "v1"
            def run(self, task):
                received.append(task)
                return AgentOutput(output="def p := True")
        task = private_task()
        with tempfile.TemporaryDirectory() as tmp, \
             patch("vcg_benchmark.reports.load_tasks", return_value=[task]), \
             patch("vcg_benchmark.reports.compute_metrics", return_value={}) as compute:
            run_benchmark(agent=Agent(), out_dir=Path(tmp), show_progress=False)
        self.assertIsInstance(received[0], AgentTask)
        self.assertNotIn("PRIVATE_", json.dumps(received[0].to_json()))
        self.assertIs(compute.call_args.args[0], task)

    def test_legacy_generation_cache_is_not_reused(self):
        agent = SubprocessAgent([sys.executable, "-c", "print('ok')"])
        identity = _generation_identity(agent)
        legacy = {key: value for key, value in identity.items() if key != "agent_protocol_version"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "generations.jsonl"
            path.write_text(json.dumps({
                "task_id": "example", "generation_identity": legacy,
                "output": "PRIVATE_OLD_GENERATION", "status": "success",
            }) + "\n")
            self.assertEqual(_load_generation_cache(path, identity), {})

    def test_non_object_metadata_is_rejected_at_load(self):
        with self.assertRaisesRegex(ValueError, "metadata_json must be an object"):
            task_from_row({"stage": "specgen", "language": "lean4", "metadata_json": "[]"}, 0)
