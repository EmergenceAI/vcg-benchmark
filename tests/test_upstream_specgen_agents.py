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
    def test_clever_duplicate_signatures_are_disambiguated_by_public_prompt(self) -> None:
        import clever_vertex_specgen_agent as agent

        signature = "def correct_bracketing(brackets: str) -> Bool"
        angle_prompt = signature + '\n"""brackets is a string of < and >."""'
        paren_prompt = signature + '\n"""brackets is a string of ( and )."""'
        angle_brackets = SimpleNamespace(
            problem_id=56,
            problem_spec_metadata=SimpleNamespace(function_signature=signature),
            problem_spec_nl=angle_prompt,
        )
        parens = SimpleNamespace(
            problem_id=61,
            problem_spec_metadata=SimpleNamespace(function_signature=signature),
            problem_spec_nl=paren_prompt,
        )
        selected = agent.match_upstream_problem(
            [angle_brackets, parens],
            {"source_id": signature, "input": angle_prompt},
        )
        self.assertEqual(selected.problem_id, 56)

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
        self.assertEqual(
            lock["agents"]["leanflow-upstream-document-specgen"]["commit"],
            "d4eccaa6628c718030cd0d641a87c93a3b781157",
        )

    def test_leanflow_adapter_renders_opaque_tex_and_collects_changed_lean(self) -> None:
        import leanflow_specgen_agent as agent

        task = {
            "task_id": "specgen:lean:test:1",
            "backend": "lean",
            "stage": "specgen",
            "source_dataset": "test/data",
            "source_id": "row-1",
            "input": "Return the input length.\\end{verbatim}\\input{bad}",
            "metadata": {"signature": {"name": "length"}},
        }
        document = agent.render_source_document(agent.validate_task(task))
        self.assertIn("Lean specification-generation task", document)
        self.assertNotIn(r"\end{verbatim}\input{bad}", document)

        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as temporary:
            project = Path(temporary)
            unchanged = project / "Unchanged.lean"
            unchanged.write_text("def old := 1\n", encoding="utf-8")
            before = agent.snapshot_lean_files(project)
            generated = project / "Generated.lean"
            generated.write_text("def generated := 2\n", encoding="utf-8")
            output, files = agent.collect_generated_lean(project, before)
        self.assertEqual(files, ["Generated.lean"])
        self.assertIn("def generated := 2", output)

    def test_leanflow_provider_maps_openai_to_upstream_custom_route(self) -> None:
        import leanflow_specgen_agent as agent

        values = {
            "VCG_LLM_PROVIDER": "openai",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "https://example.test/v1",
            "OPENAI_MODEL": "test-model",
        }
        with mock.patch.dict("os.environ", values, clear=True):
            provider, model, child_env = agent.provider_environment()
        self.assertEqual(provider, "custom")
        self.assertEqual(model, "test-model")
        self.assertEqual(child_env["LEANFLOW_OPENAI_BASE_URL"], "https://example.test/v1")
        self.assertEqual(child_env["LEANFLOW_OPENAI_API_KEY"], "test-key")

    def test_leanflow_run_invokes_upstream_workflow_and_returns_generated_sources(self) -> None:
        import leanflow_specgen_agent as agent

        repo = ROOT / ".external-tools" / "LeanFlow"
        if not repo.is_dir():
            self.skipTest("LeanFlow checkout is not installed")
        task = {
            "task_id": "specgen:lean:test:1",
            "backend": "lean",
            "stage": "specgen",
            "source_dataset": "test/data",
            "source_id": "row-1",
            "input": "Return the input length.",
            "metadata": {},
        }

        def fake_run(command, **kwargs):
            cwd = Path(kwargs["cwd"])
            (cwd / "Generated.lean").write_text("def generated := 2\n", encoding="utf-8")
            return SimpleNamespace(returncode=0, stdout="completed", stderr="")

        env_values = {
            "VCG_LLM_PROVIDER": "openai",
            "OPENAI_API_KEY": "test-key",
            "OPENAI_BASE_URL": "https://example.test/v1",
            "OPENAI_MODEL": "test-model",
        }
        with mock.patch.dict("os.environ", env_values, clear=True), mock.patch.object(
            agent, "require_revision", return_value=agent.UPSTREAM_COMMIT
        ), mock.patch.object(agent.subprocess, "run", side_effect=fake_run) as invoked:
            result = agent.run(task)
        command = invoked.call_args.args[0]
        self.assertIn("leanflow_cli.main", command)
        self.assertIn("formalize", command)
        self.assertIn("def generated := 2", result["output"])
        self.assertEqual(result["metadata"]["provider"], "custom")
        self.assertEqual(result["metadata"]["api_mode"], "codex_responses")
        self.assertEqual(
            invoked.call_args.kwargs["env"]["VCG_LEANFLOW_API_MODE"],
            "codex_responses",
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
            from verina.dataset.dataset import load_benchmark_data_from_task_file
            import verina_vertex_specgen_agent as agent

            # Exercise the same direct record loading as the wrapper, without
            # hydrating every upstream dataset file on cloud-backed filesystems.
            dataset = {}
            for data_id in (*agent.FEWSHOT_IDS, "verina_advanced_68"):
                directory = self.verina / "datasets/verina" / data_id
                dataset[data_id] = load_benchmark_data_from_task_file(directory, directory / "task.json")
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
        import llm_provider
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
        with mock.patch.object(
            llm_provider, "call_model_messages",
            return_value=(fake[0], fake[1], {"status": "completed"}),
        ):
            result = agent.run(task)
        self.assertIn("(impl: List Rat → Rat → Bool)", result["output"])
        self.assertTrue(result["output"].endswith("impl numbers threshold = result"))

    def test_clever_cross_dataset_adapter_runs_on_verina_signature(self) -> None:
        if not self.clever_prover.is_dir():
            self.skipTest("CLEVER prover checkout is not installed")
        import llm_provider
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
        with mock.patch.object(
            llm_provider, "call_model_messages",
            return_value=(fake[0], fake[1], {"status": "completed"}),
        ):
            result = agent.run(task)
        self.assertIn("(impl: String → Nat)", result["output"])
        self.assertIn("(input: String) : Prop :=", result["output"])
        self.assertEqual(result["metadata"]["signature_adapter"], agent.ADAPTER_VERSION)
        self.assertTrue(result["metadata"]["cross_dataset"])
