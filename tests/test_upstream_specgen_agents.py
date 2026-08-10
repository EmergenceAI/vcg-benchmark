from __future__ import annotations

import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest import TestCase, mock


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


class UpstreamAgentContractTests(TestCase):
    def test_lock_records_exact_revisions(self) -> None:
        lock = json.loads((ROOT / "upstream-specgen-lock.json").read_text())
        self.assertEqual(lock["schema_version"], 1)
        self.assertEqual(
            lock["agents"]["verina-upstream-baseline-specgen"]["commit"],
            "d12090a87619cbfcc43b83a8cb08f6deda1ecea8",
        )
        self.assertEqual(
            lock["agents"]["clever-upstream-few-shot-specgen"]["commit"],
            "99593c2e983a233e51e6f1d3a29b8b5224050e4b",
        )

    def test_wrong_source_is_rejected_before_provider_call(self) -> None:
        from upstream_agent_common import read_task

        with mock.patch("sys.stdin", SimpleNamespace(read=lambda: "{}")):
            with self.assertRaises(ValueError):
                read_task(expected_source="sunblaze-ucb/verina")

    def test_vertex_bridge_preserves_upstream_messages(self) -> None:
        import claude_vertex_agent as bridge

        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps(
            {
                "content": [{"type": "text", "text": "generated"}],
                "usage": {"input_tokens": 10, "output_tokens": 2},
            }
        ).encode()
        messages = [
            {"role": "system", "content": "upstream system"},
            {"role": "user", "content": "upstream example input"},
            {"role": "assistant", "content": "upstream example output"},
            {"role": "user", "content": "upstream task"},
        ]
        with mock.patch.object(bridge, "access_token", return_value="token"), mock.patch(
            "urllib.request.urlopen", return_value=response
        ) as opened:
            text, usage = bridge.call_claude_messages(
                messages, max_tokens=5000, temperature=0.75, stop_sequences=["[END]"]
            )
        payload = json.loads(opened.call_args.args[0].data)
        self.assertEqual(payload["system"], "upstream system")
        self.assertEqual(payload["messages"], messages[1:])
        self.assertEqual(payload["stop_sequences"], ["[END]"])
        self.assertEqual(text, "generated")
        self.assertEqual(usage["output_tokens"], 2)

    def test_claude_code_global_region_is_mapped_to_partner_region(self) -> None:
        import claude_vertex_agent as bridge
        import upstream_agent_common as common

        env = {
            "ANTHROPIC_VERTEX_PROJECT_ID": "test-project",
            "ANTHROPIC_VERTEX_REGION": "global",
            "VERTEX_LOCATION": "global",
        }
        with mock.patch.dict("os.environ", env, clear=True):
            self.assertEqual(bridge.vertex_config()[1], "us-east5")
            self.assertEqual(common.vertex_config()[1], "us-east5")

    def test_explicit_benchmark_vertex_region_wins(self) -> None:
        import claude_vertex_agent as bridge
        import upstream_agent_common as common

        env = {
            "VCG_CLAUDE_VERTEX_REGION": "europe-west1",
            "ANTHROPIC_VERTEX_REGION": "global",
        }
        with mock.patch.dict("os.environ", env, clear=True):
            self.assertEqual(bridge.vertex_config()[1], "europe-west1")
            self.assertEqual(common.vertex_config()[1], "europe-west1")


class InstalledUpstreamSmokeTests(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.verina = ROOT / ".external-tools/verina"
        cls.clever = ROOT / ".external-tools/clever"
        cls.clever_prover = ROOT / ".external-tools/clever-prover"

    def test_verina_uses_upstream_records_demos_and_renderer(self) -> None:
        if not self.verina.is_dir():
            self.skipTest("VERINA checkout is not installed")
        sys.path.insert(0, str(self.verina / "src"))
        try:
            from verina.dataset.dataset import load_dataset
            import verina_vertex_specgen_agent as agent

            dataset = {item.data_id: item for item in load_dataset()}
            self.assertTrue(set(agent.FEWSHOT_IDS).issubset(dataset))
            generated = SimpleNamespace(
                imports="", precond_aux="", precond="True",
                postcond_aux="", postcond="True",
            )
            rendered = agent.render_upstream_spec(dataset["verina_advanced_68"], generated)
            self.assertIn("def runLengthEncoder_precond", rendered)
            self.assertIn("def runLengthEncoder_postcond", rendered)
        finally:
            sys.path.remove(str(self.verina / "src"))

    def test_clever_runs_upstream_formatter_and_parser(self) -> None:
        if not self.clever.is_dir() or not self.clever_prover.is_dir():
            self.skipTest("CLEVER checkouts are not installed")
        import claude_vertex_agent
        import clever_vertex_specgen_agent as agent

        task = {
            "source_dataset": "amitayusht/clever",
            "source_id": "def has_close_elements(numbers: List[float], threshold: float) -> bool",
            "input": "def has_close_elements(numbers: List[float], threshold: float) -> bool\n"
            '"""Check if any two numbers are closer than the threshold."""',
            "stage": "specgen",
            "metadata": {},
        }
        fake = (
            "[GENERATED SPECIFICATION]\n"
            "∃ result, impl numbers threshold = result\n[END]",
            {"input_tokens": 1, "output_tokens": 1},
        )
        with mock.patch.object(claude_vertex_agent, "call_claude_messages", return_value=fake):
            result = agent.run(task)
        self.assertIn("(impl: List Rat → Rat → Bool)", result["output"])
        self.assertTrue(result["output"].endswith("impl numbers threshold = result"))

    def test_clever_cross_dataset_adapter_runs_on_verina_signature(self) -> None:
        if not self.clever_prover.is_dir():
            self.skipTest("CLEVER prover checkout is not installed")
        import claude_vertex_agent
        import clever_vertex_verina_specgen_agent as agent

        task = {
            "source_dataset": "sunblaze-ucb/verina",
            "source_id": "verina_test",
            "input": "Return the length of the input string.",
            "stage": "specgen",
            "metadata": {
                "signature": {
                    "name": "stringLength",
                    "parameters": {
                        "param_name": ["input"],
                        "param_type": ["String"],
                    },
                    "return_type": "Nat",
                }
            },
        }
        fake = (
            "[GENERATED SPECIFICATION]\n"
            "∃ result, impl input = result ∧ result = input.length\n[END]",
            {"input_tokens": 1, "output_tokens": 1},
        )
        with mock.patch.object(claude_vertex_agent, "call_claude_messages", return_value=fake):
            result = agent.run(task)
        self.assertIn("(impl: String → Nat)", result["output"])
        self.assertIn("(input: String) : Prop :=", result["output"])
        self.assertEqual(result["metadata"]["signature_adapter"], agent.ADAPTER_VERSION)
        self.assertTrue(result["metadata"]["cross_dataset"])
