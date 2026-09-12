import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from verina_vertex_specgen_agent import clever_type_to_lean, parse_clever_signature


class VerinaCleverAdapterTests(unittest.TestCase):
    def test_parses_public_clever_signature(self):
        self.assertEqual(
            parse_clever_signature("def solve(string : String) -> String"),
            ("solve", [("string", "String")], "String"),
        )

    def test_keeps_nested_type_commas_inside_parameter(self):
        self.assertEqual(
            parse_clever_signature("def combine(xs : List (Nat × Nat), n : Nat) -> Nat"),
            ("combine", [("xs", "List (Nat × Nat)"), ("n", "Nat")], "Nat"),
        )

    def test_rejects_unknown_signature_shapes(self):
        with self.assertRaisesRegex(ValueError, "unsupported CLEVER function signature"):
            parse_clever_signature("theorem P : True")

    def test_translates_common_python_annotations_to_lean_types(self):
        self.assertEqual(clever_type_to_lean("List[float]"), "List Float")
        self.assertEqual(clever_type_to_lean("Tuple[int, Optional[str]]"), "Int × Option String")
        self.assertEqual(clever_type_to_lean("List Nat"), "List Nat")


if __name__ == "__main__":
    unittest.main()
