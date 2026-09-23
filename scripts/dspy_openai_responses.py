"""DSPy transport using the benchmark's shared OpenAI Responses implementation."""
import asyncio
import json
import os
from pathlib import Path

from dspy.clients.base_lm import BaseLM
from openai.types.responses import Response

from llm_provider import call_openai_messages, env, model_name


class OpenAIResponsesLM(BaseLM):
    def __init__(self, max_tokens: int, temperature: float | None = None):
        super().__init__(model=model_name(), model_type="responses", max_tokens=max_tokens,
                         temperature=temperature, cache=False)
        self.provider_calls = []

    def _record(self, entry):
        trace = os.environ.get("VCG_VERINA_TRACE_PATH")
        if trace:
            path = Path(trace)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(entry, ensure_ascii=True) + "\n")

    def forward(self, prompt=None, messages=None, **kwargs):
        options = {**self.kwargs, **kwargs}
        conversation = messages or [{"role": "user", "content": prompt or ""}]
        text_format = options.get("response_format")
        if isinstance(text_format, type) and hasattr(text_format, "model_json_schema"):
            text_format = {"type": "json_schema", "name": text_format.__name__,
                           "schema": text_format.model_json_schema()}
        request = {"api": "responses", "model": self.model,
                   "reasoning_effort": env("OPENAI_REASONING_EFFORT", "medium"),
                   "max_output_tokens": options["max_tokens"], "messages": conversation}
        self._record({"phase": "request", **request})
        text, usage, raw = call_openai_messages(
            conversation, max_tokens=options["max_tokens"],
            temperature=options.get("temperature"), text_format=text_format,
        )
        evidence = {"request": request, "response": raw, "usage": usage}
        self.provider_calls.append(evidence)
        self._record({"phase": "response", **evidence})
        if raw.get("status") == "incomplete":
            raise RuntimeError("OpenAI response incomplete: " + str(raw.get("incomplete_details")))
        if not text:
            raise RuntimeError("OpenAI response contains no output text")
        return Response.model_validate(raw)

    async def aforward(self, prompt=None, messages=None, **kwargs):
        return await asyncio.to_thread(self.forward, prompt, messages, **kwargs)
