"""Integrity checks for the frozen audit, not tests of semantic correctness."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("core_audit", ROOT / "scripts/audit_lean_specgen_core.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class CoreCorpusAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = audit.DEFAULT_OUT
        cls.rows = [json.loads(line) for line in (cls.out / "rows.jsonl").read_text(encoding="utf-8").splitlines()]

    def test_aux_marker_is_not_confused_with_contract(self):
        text = "-- !benchmark @start precond_aux\ndef helper := True\n-- !benchmark @end precond_aux\n-- !benchmark @start precond\nTrue\n-- !benchmark @end precond\n"
        self.assertEqual(audit.section(text, "precond"), "True")
        self.assertEqual(audit.section(text, "precond_aux"), "def helper := True")

    def test_every_current_core_task_has_hash_bound_review(self):
        tasks = audit.load_tasks(backend="lean", source_datasets=audit.SOURCES)
        notes = json.loads((self.out / "review_notes.json").read_text(encoding="utf-8"))
        self.assertEqual(len(tasks), 350)
        self.assertEqual(len(self.rows), 350)
        self.assertEqual({r["audit_index"] for r in self.rows}, set(range(350)))
        for row, task in zip(self.rows, tasks, strict=True):
            note = notes[str(row["audit_index"])]
            self.assertEqual(row["task_id"], task.task_id)
            self.assertNotEqual(row["intent_review"], "not_reviewed")
            for field, value in (("input_sha256", task.input), ("reference_sha256", task.reference),
                                 ("agent_payload_sha256", json.dumps(task.agent_task.to_json(), sort_keys=True))):
                self.assertEqual(row[field], audit.sha(value))
                self.assertEqual(note[field], row[field])
            self.assertNotIn("reference", row["agent_task"])
            self.assertTrue(row["review_notes"])

    def test_counterexamples_use_exact_exported_references_without_admissions(self):
        text = (self.out / "reference_counterexamples.lean").read_text(encoding="utf-8")
        for index in (0, 7, 12, 44, 71):
            body = re.search(rf"namespace Row{index}\b(.*?)end Row{index}\b", text, re.S).group(1)
            self.assertIn(self.rows[index]["reference"].strip(), body)
        self.assertNotRegex(audit.uncomment(text), r"\b(sorry|admit|axiom)\b")
        result = json.loads((self.out / "counterexample_results.json").read_text(encoding="utf-8"))
        self.assertEqual(result["returncode"], 0)
        self.assertEqual(result["source_sha256"], hashlib.sha256((self.out / "reference_counterexamples.lean").read_bytes()).hexdigest())

    def test_related_groups_resolve_and_native_status_is_honest(self):
        families = json.loads((self.out / "family_review.json").read_text(encoding="utf-8"))
        for family in families:
            self.assertTrue(set(family["rows"]).issubset(range(350)))
        self.assertEqual(sum(bool(r["used_as_demonstration_by"]) for r in self.rows), 2)
        for row in self.rows:
            native = row["native_compilation"]
            self.assertIn(native["status"], ("passed", "failed", "unavailable", "stale_result_not_used"))
            if native["status"] in ("passed", "failed"):
                self.assertEqual(native["toolchain"], row["native_toolchain_required"])
                artifact = ROOT / native["artifact"]
                self.assertEqual(audit.sha(artifact.read_text(encoding="utf-8")), native["artifact_sha256"])
            if native["status"] == "failed":
                self.assertEqual(row["release_eligibility"], "hold_native_reference_rejected")
            elif native["status"] == "passed" and row.get("upstream_native_compilation", {}).get("status") == "passed":
                self.assertEqual(row["release_eligibility"], "hold_pending_adjudication")
            else:
                self.assertEqual(row["release_eligibility"], "hold_pending_native_validation_and_adjudication")


if __name__ == "__main__":
    unittest.main()
