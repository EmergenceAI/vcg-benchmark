import unittest
import json
from pathlib import Path
from vcg_benchmark.metrics.lean.contracts import ContractError, extract_contract
from vcg_benchmark.metrics.lean.verina import _lean_literal
from vcg_benchmark.dashboard import build_dashboard_payload

class ContractTests(unittest.TestCase):
    def extract(self, text):
        return extract_contract(text, ["x"], ["Nat"], "Nat")

    def test_sequence_test_literal_conversion(self):
        self.assertEqual(_lean_literal([1, 2], "Array Nat"), "#[1, 2]")
        self.assertEqual(_lean_literal([1, 2], "List Nat"), "[1, 2]")

    def test_actual_saved_declarations_are_retained(self):
        rows = json.loads((Path(__file__).parent / "fixtures/saved_contract_failures.json").read_text(encoding="utf-8"))
        for row in rows:
            with self.subTest(agent=row["agent"]):
                sig = row["signature"]
                c = extract_contract(row["prediction"], sig["parameters"]["param_name"], sig["parameters"]["param_type"], sig["return_type"])
                self.assertEqual(c.declarations, row["prediction"].strip())
                self.assertIn(c.entrypoint, c.declarations)

    def test_attributes_and_dependency_are_preserved(self):
        text = "@[reducible, simp]\ndef f_precond (x : Nat) : Prop := x > 0\n\n@[reducible, simp]\ndef f_postcond (x : Nat) (result : Nat) (h : f_precond x) : Prop := result > x"
        c = self.extract(text)
        self.assertEqual(c.declarations, text)
        self.assertEqual(c.precondition, "f_precond x")
        self.assertTrue(c.dependent)
        self.assertIn("f_postcond x result h_pre", c.post_source("(x : Nat)", "Nat"))

    def test_helper_before_entrypoint(self):
        text = "def helper (n : Nat) : Nat := n + 1\ndef problem_spec (impl : Nat -> Nat) (x : Nat) : Prop := impl x = helper x"
        c = self.extract(text)
        self.assertEqual(c.entrypoint, "problem_spec")
        self.assertIn("def helper", c.declarations)
        self.assertIsNone(c.precondition)

    def test_input_guard_is_explicit_and_requires_evidence(self):
        c = self.extract("def problem_spec (impl : Nat -> Nat) (z : Nat) : Prop := z > 0 -> impl z > z")
        self.assertIn("z > 0", c.precondition)
        self.assertTrue(c.dependent)

    def test_implementation_dependent_guard_is_not_assumed_precondition(self):
        c = self.extract("def problem_spec (impl : Nat -> Nat) (x : Nat) : Prop := impl x > 0 -> impl x > x")
        self.assertIsNone(c.precondition)

    def test_ambiguity_does_not_select_first_definition(self):
        with self.assertRaisesRegex(ContractError, "ambiguous"):
            self.extract("def first_spec (x : Nat) (y : Nat) : Prop := x = y\ndef other_spec (x : Nat) (y : Nat) : Prop := x < y")

    def test_comments_do_not_create_declarations_or_admissions(self):
        c = self.extract("-- sorry is a word in a comment\nTrue\n\nresult > x")
        self.assertEqual(c.strategy, "body_pair")

    def test_legacy_scorer_is_hidden_but_other_unknown_is_visible(self):
        payload = build_dashboard_payload([{"backend": "lean", "agent": {"name": "test"}, "metrics": {"leanscorer": 0.75, "gted": None, "typecheck_ok": True}}])
        self.assertNotIn("leanscorer", payload["table_columns"])
        self.assertIn("gted", payload["table_columns"])

if __name__ == "__main__": unittest.main()
