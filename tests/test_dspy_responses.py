import asyncio
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import dspy
from dspy_openai_responses import OpenAIResponsesLM


class ResponsesTransportTests(unittest.TestCase):
    @patch.dict(os.environ, {'OPENAI_API_KEY': 'test-key', 'OPENAI_MODEL': 'gpt-5.6',
                            'OPENAI_REASONING_EFFORT': 'medium', 'VCG_VERINA_TRACE_PATH': ''})
    @patch('llm_provider._request')
    def test_upstream_style_dspy_call_uses_responses_and_keeps_evidence(self, request):
        request.return_value = {
            'id': 'resp_test', 'object': 'response', 'created_at': 1, 'model': 'gpt-5.6',
            'status': 'completed', 'error': None, 'incomplete_details': None,
            'instructions': None, 'metadata': {}, 'parallel_tool_calls': False,
            'temperature': 1, 'top_p': 1, 'tool_choice': 'auto', 'tools': [],
            'output': [{'id': 'msg_test', 'type': 'message', 'role': 'assistant',
                        'status': 'completed', 'content': [{'type': 'output_text',
                        'text': '[[ ## answer ## ]]\n2\n[[ ## completed ## ]]', 'annotations': []}]}],
            'usage': {'input_tokens': 10, 'output_tokens': 5, 'total_tokens': 15,
                      'input_tokens_details': {'cached_tokens': 0, 'cache_write_tokens': 0},
                      'output_tokens_details': {'reasoning_tokens': 0}},
        }
        lm = OpenAIResponsesLM(max_tokens=123)
        async def generate():
            with dspy.context(lm=lm):
                return await dspy.Predict('question -> answer').acall(question='1+1?')
        self.assertEqual(asyncio.run(generate()).answer, '2')
        url, payload, headers, timeout = request.call_args.args
        self.assertTrue(url.endswith('/responses'))
        self.assertEqual(payload['reasoning'], {'effort': 'medium'})
        self.assertEqual(payload['max_output_tokens'], 123)
        self.assertIn('instructions', payload)
        self.assertEqual(payload['input'][-1]['role'], 'user')
        self.assertEqual(lm.provider_calls[0]['response']['id'], 'resp_test')
        self.assertNotIn('test-key', str(lm.provider_calls))
