import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check_native_references import artifacts, split_export
from audit_lean_specgen_core import DEFAULT_OUT, normalized, section, uncomment


class NativeReferenceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [json.loads(line) for line in (DEFAULT_OUT / "rows.jsonl").read_text(encoding="utf-8").splitlines()]

    def test_all_rows_have_two_full_contract_artifacts(self):
        for row in self.rows:
            with self.subTest(row=row["audit_index"]):
                generated = artifacts(row)
                self.assertEqual(set(generated), {"exported_contract", "upstream_contract"})
                if row["audit_index"] >= 161:
                    self.assertIn("_precond", generated["exported_contract"])
                    self.assertIn("_postcond", generated["exported_contract"])
                    self.assertNotIn("_spec_satisfied", generated["upstream_contract"])
                else:
                    self.assertIn(row["reference"], generated["exported_contract"])

    def test_export_split_retains_all_text_and_known_native_precondition(self):
        for row in self.rows[161:]:
            with self.subTest(row=row["audit_index"]):
                parts = split_export(row["reference"])
                self.assertEqual(normalized("\n\n".join(p for p in parts if p)), normalized(row["reference"]))
                if row["source_precondition_body_present"]:
                    native = section((ROOT / row["source_file"]).read_text(encoding="utf-8"), "precond")
                    self.assertEqual(normalized(uncomment(parts[1])), normalized(uncomment(native)))

    def test_context_and_auxiliaries_are_not_mistaken_for_target_predicate(self):
        self.assertNotIn("import Mathlib", artifacts(self.rows[161])["upstream_contract"])
        self.assertEqual(artifacts(self.rows[169])["exported_contract"].count("def isSpaceCommaDot"), 1)
        self.assertNotIn("\n-def problem_spec", artifacts(self.rows[45])["upstream_contract"])
        clever = artifacts(self.rows[98])["exported_contract"]
        self.assertLess(clever.index("import Std"), clever.index("set_option autoImplicit"))
        parts = split_export(self.rows[169]["reference"])
        self.assertIn("def isSpaceCommaDot", parts[0])
        self.assertEqual(parts[1], "True")
        self.assertTrue(parts[3].startswith("let cs"))
        generated = artifacts(self.rows[279])["exported_contract"]
        self.assertIn("structure Map", generated)
        self.assertIn("def find?", generated)
        self.assertIn("def update_map_precond", generated)
        self.assertIn("noncomputable def check_derivative", artifacts(self.rows[61])["exported_contract"])
        generated = artifacts(self.rows[198])["exported_contract"]
        self.assertEqual(generated.count("import Std.Data.HashMap"), 1)
        self.assertLess(generated.index("import Std.Data.HashMap"), generated.index("open Std"))


if __name__ == "__main__":
    unittest.main()
