import os
import sys
import unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from vcg_benchmark.metrics.lean.adapters.mathesis import run_mathesis_leanscorer

class ResponsesScorerTests(unittest.TestCase):
    def test_preserves_prompt_and_records_response_provenance(self):
        import types
        fake = types.ModuleType("leanscorer")
        def score(question, prediction):
            result = fake.call_api("original upstream prompt", "first")
            return {"lean_score": 0.5, "upstream_response": result}
        fake.process_question = score
        with patch.dict(os.environ, {"VCG_LEANSCORER_PROVIDER":"openai_responses", "OPENAI_MODEL":"gpt-5.6", "OPENAI_REASONING_EFFORT":"medium"}), patch.dict(sys.modules, {"leanscorer":fake}), patch("llm_provider.call_openai_messages", return_value=("answer", {"input_tokens":5}, {"status":"completed","model":"gpt-5.6-sol"})) as api:
            result = run_mathesis_leanscorer("question", "prediction")
        self.assertTrue(result.available)
        self.assertEqual(api.call_args.args[0], [{"role":"user","content":"original upstream prompt"}])
        provenance = result.metrics["raw"]["evaluation_api_provenance"]
        self.assertEqual(provenance["reasoning_effort"],"medium")
        self.assertEqual(provenance["calls"][0]["response"]["model"],"gpt-5.6-sol")

class JudgeBoxTests(unittest.TestCase):
    def test_equivalent_wrappers_preserve_labels_and_penalties(self):
        import importlib.util
        from vcg_benchmark.metrics.lean.adapters.mathesis import repair_judge_box_format
        path=Path(__file__).resolve().parents[1]/".external-tools/Mathesis/leanscorer.py"
        spec=importlib.util.spec_from_file_location("upstream_mathesis_test",path)
        lib=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lib)
        for labels in (["Perfectly match"], ["Perfectly match","Major inconsistency"], ["Minor inconsistency"]):
            canonical=" ".join("\\box{"+x+"}" for x in labels)
            wrapped=" ".join("\\boxed{\\text{"+x+"}}" for x in labels)
            expected=lib.sugeno_integral(lib.extract_box_content(canonical))
            result=repair_judge_box_format({"prompt2_output":wrapped,"lean_score":0,"evaluations":""},lib)
            self.assertEqual(result["lean_score"],expected)
            self.assertNotIn("error",result)
        self.assertEqual(repair_judge_box_format({"prompt2_output":"no ratings"},lib)["error"],"unparsed_judge_ratings")
