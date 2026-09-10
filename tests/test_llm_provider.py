from __future__ import annotations

import json
from pathlib import Path
import sys
from unittest import TestCase, mock


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import llm_provider


class LlmProviderTests(TestCase):
    def test_openai_is_default_and_requires_standard_key(self) -> None:
        with mock.patch.dict("os.environ", {}, clear=True):
            self.assertEqual(llm_provider.provider_name(), "openai")
            self.assertEqual(llm_provider.model_name(), "gpt-5.6")
            with self.assertRaisesRegex(RuntimeError, "OPENAI_API_KEY"):
                llm_provider.openai_api_key()

    def test_openai_responses_request_preserves_conversation(self) -> None:
        response = mock.MagicMock()
        response.__enter__.return_value = response
        response.read.return_value = json.dumps({
            "status": "completed",
            "output": [{"type": "message", "content": [
                {"type": "output_text", "text": "generated[END]ignored"}
            ]}],
            "usage": {"input_tokens": 10, "output_tokens": 2},
        }).encode()
        messages = [
            {"role": "system", "content": "system"},
            {"role": "user", "content": "example"},
            {"role": "assistant", "content": "answer"},
            {"role": "user", "content": "task"},
        ]
        with mock.patch.dict("os.environ", {"OPENAI_API_KEY": "secret"}, clear=True), mock.patch(
            "urllib.request.urlopen", return_value=response
        ) as opened:
            text, usage, _ = llm_provider.call_model_messages(
                messages, max_tokens=5000, temperature=0.75, stop_sequences=["[END]"]
            )
        request = opened.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(request.full_url, "https://api.openai.com/v1/responses")
        self.assertEqual(request.headers["Authorization"], "Bearer secret")
        self.assertEqual(payload["instructions"], "system")
        self.assertEqual(payload["input"], messages[1:])
        self.assertNotIn("temperature", payload)
        self.assertEqual(text, "generated[END]")
        self.assertEqual(usage["output_tokens"], 2)

    def test_legacy_vertex_provider_remains_selectable(self) -> None:
        with mock.patch.dict("os.environ", {"VCG_LLM_PROVIDER": "claude_vertex"}, clear=True):
            self.assertEqual(llm_provider.provider_name(), "claude_vertex")
            self.assertEqual(llm_provider.provider_metadata_name(), "vertex-ai")
