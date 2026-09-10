"""Guard report taxonomy coverage and evidence distinctions during refactors."""

import json
import unittest

from vcg_benchmark.metrics import metric_catalog, metric_catalog_json, metric_names
from vcg_benchmark.metrics.lean.taxonomy import LEAN_SPECGEN_TAXONOMY


class LeanMetricTaxonomyTests(unittest.TestCase):
    def test_catalog_covers_every_public_metric(self):
        definitions = metric_catalog("lean")
        self.assertEqual({d.name for d in definitions}, set(metric_names("lean")))
        self.assertEqual({d.name for d in definitions}, set(LEAN_SPECGEN_TAXONOMY))
        for d in definitions:
            self.assertTrue(d.family, d.name)
            self.assertTrue(d.evidence_scope, d.name)
            self.assertTrue(set(d.depends_on) <= set(metric_names("lean")))
        exported = metric_catalog_json("lean")
        self.assertEqual(json.loads(json.dumps(exported)), exported)

    def test_oracle_requirements_distinguish_reference_free_metrics(self):
        definitions = {d.name: d for d in metric_catalog("lean")}
        requiring_reference = {
            name for name, d in definitions.items() if "reference_spec" in d.inputs
        }
        self.assertEqual(requiring_reference, {
            "normalized_exact_match", "signature_f1", "logical_atom_f1",
            "beq", "gted", "signal_coverage_cell",
        })
        self.assertIn("natural_language_intent", definitions["leanscorer"].inputs)
        self.assertIn("positive_examples", definitions["positive_test_recall"].inputs)
        self.assertEqual(definitions["gted"].family, "reference_similarity")
        self.assertEqual(definitions["beq"].family, "reference_equivalence")
        self.assertEqual(definitions["soundness_status"].evidence_scope, "bundled_finite_examples")
