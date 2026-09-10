from __future__ import annotations

import unittest

from vcg_benchmark.lean import LeanAnalysis
from vcg_benchmark.leanaide_integration import (
    candidate_rank,
    concise_recovery_diagnostics,
    recover_candidate,
    render_definition_text,
    response_candidates,
)
from vcg_benchmark.source_normalization import normalize_task


def accepted_analysis(text: str, **_: object) -> LeanAnalysis:
    return LeanAnalysis(
        role="prediction", raw_text=text, source_text=text, declarations=(),
        diagnostics=(), exit_code=0, lean_found=True,
    )


class SourceNormalizationTests(unittest.TestCase):
    def test_clever_uses_signature_and_decide_without_private_tests(self) -> None:
        base = {
            "source_dataset": "amitayusht/clever", "source_id": "c1",
            "input": "def f(x: int) -> bool\n\"\"\"True iff x is positive.\"\"\"",
            "metadata": {"function_signature": "def f(x: int) -> bool",
                         "test_cases": '[{"input":[1],"expected_output":true}]'},
        }
        normalized = normalize_task({**base, "output": "SECRET", "reference": "SECRET"})
        clean = normalize_task(base)
        self.assertEqual(normalized, clean)
        self.assertEqual(normalized.adapter, "clever")
        self.assertEqual(normalized.examples, ())
        self.assertNotIn("test_cases", normalized.structured_metadata)
        self.assertIn("decide", normalized.boolean_convention)

    def test_registry_distinguishes_algoveri_implementation(self) -> None:
        normalized = normalize_task({
            "source_dataset": "zzzzzhy/algoveri", "source_id": "a1",
            "input": "Implement the method search and verify it.", "metadata": {},
        })
        self.assertEqual(normalized.artifact_kind, "implementation")

    def test_clever_non_boolean_task_does_not_receive_boolean_guidance(self) -> None:
        normalized = normalize_task({
            "source_dataset": "amitayusht/clever",
            "source_id": "f",
            "input": "def f(n: int) -> List[int]\nReturn a list.",
            "metadata": {"function_signature": "def f(n: int) -> List[int]"},
        })
        self.assertEqual(normalized.boolean_convention, "")


class PromptAndRecoveryTests(unittest.TestCase):
    def test_minimal_renderer_includes_behavior_once_and_constraints(self) -> None:
        task = normalize_task({
            "source_dataset": "unknown", "source_id": "x",
            "input": "OBSERVABLE BEHAVIOR", "metadata": {},
        })
        rendered = render_definition_text(task)
        self.assertEqual(rendered.count("OBSERVABLE BEHAVIOR"), 1)
        self.assertIn("opaque binder", rendered)
        self.assertIn("computational helpers", rendered)
        self.assertIn("do not use `List.get?`", rendered)
        self.assertNotIn("Lean code only", rendered)

    def test_renderer_uses_implementation_artifact_kind_without_requesting_algorithm(self) -> None:
        task = normalize_task({
            "source_dataset": "zzzzzhy/algoveri", "source_id": "a1",
            "input": "Implement a graph algorithm.", "metadata": {},
        })
        rendered = render_definition_text(task)
        self.assertIn("Source artifact kind: implementation", rendered)
        self.assertIn("Do not synthesize its algorithm", rendered)

    def test_collects_all_parsed_and_unparsed_candidates(self) -> None:
        candidates = response_candidates({"outputs": [
            {"parsed": {"text": "one"}, "unparsed": {"text": "two"}},
            {"unparsed": {"text": "three"}},
        ]})
        self.assertEqual([c["text"] for c in candidates], ["one", "two", "three"])

    def test_recovers_prose_before_valid_declaration(self) -> None:
        source = "Reasoning first.\n\ndef problem_spec (impl : Nat → Nat) : Prop := impl 0 = 0"
        recovered, detail = recover_candidate(source, analyzer=accepted_analysis)
        self.assertTrue(recovered.startswith("def problem_spec"))
        self.assertEqual(detail["extraction_method"], "command_suffix")

    def test_rejects_helpers_duplicates_imports_and_sorries(self) -> None:
        bad = [
            "def helper := 1\ndef problem_spec (impl : Nat → Nat) : Prop := True",
            "def problem_spec (impl : Nat → Nat) : Prop := True\ndef problem_spec (impl : Nat → Nat) : Prop := True",
            "import Mathlib\ndef problem_spec (impl : Nat → Nat) : Prop := True",
            "def problem_spec (impl : Nat → Nat) : Prop := by sorry",
            "def problem_spec (impl : Nat → Nat) : Prop := let rec go := fun n => n; go 0 = 0",
        ]
        for source in bad:
            with self.subTest(source=source):
                recovered, detail = recover_candidate(source, analyzer=accepted_analysis)
                self.assertEqual(recovered, "")
                self.assertEqual(detail["status"], "artifact_shape_failed")

    def test_candidate_ranking_prefers_parsed_impl_with_fewer_errors(self) -> None:
        candidates = [
            {"kind": "unparsed", "text": "def problem_spec : Prop := True", "diagnostic": {}},
            {"kind": "parsed", "text": "def problem_spec (impl : Nat → Nat) : Prop := missing",
             "diagnostic": {"cmdErrors": ["one"]}},
        ]
        self.assertEqual(sorted(candidates, key=candidate_rank)[0], candidates[1])

    def test_concise_diagnostics_include_lean_messages(self) -> None:
        detail = {
            "attempts": [{"validation": {"status": "elaboration_failed", "analysis": {
                "diagnostics": [{"message": "Unknown identifier `missing`"}],
            }}}],
        }
        self.assertEqual(
            concise_recovery_diagnostics(detail), ["Unknown identifier `missing`"]
        )


if __name__ == "__main__":
    unittest.main()
