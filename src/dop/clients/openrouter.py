"""OpenRouter client: the vLLM client's chat protocol, OpenRouter's routing.

Config:   OPENROUTER_API_KEY; OPENROUTER_MODEL (or model=), e.g.
          deepseek/deepseek-v4.1-flash; OPENROUTER_PROVIDER (or provider=),
          an endpoint tag such as "deepinfra/fp8". All may go in .env.

OpenRouter speaks the same OpenAI chat API as vLLM, so messages, tool
calls, retries and the usage split come from VLLMClient. What differs:

Provider pinning
----------------
A model is served by many providers, at different quantizations. Left
to itself OpenRouter picks one per request, so a run could mix them.
With a provider set, every call goes to that endpoint and nowhere else
(allow_fallbacks false; require_parameters so tools and seed are
honoured); if it is down, the call fails and the run is re-run later.
Pin one for any comparison.

Prompt estimates are calibrated, not exact
------------------------------------------
There is no /tokenize. The provider adds hidden tokens (its tool-calling
prompt, the chat template), so a prompt is a fixed overhead plus a
per-character cost, and both are learned from billed calls:

- Same conversation: if a prompt billed earlier is a prefix of this one
  (same tools; this conversation extends it), the estimate is that bill
  plus the learned rate times the characters added. Agents grow their
  conversation one turn at a time, so this is within a few tokens, as
  vLLM's exact counts are. That matters: the agent loop forces an answer
  when the next step's estimate no longer fits.
- New conversation, known system prompt + tools: the shortest prompt
  billed with that pair (a fresh conversation, usually), plus the rate
  times the difference in length.
- Unknown pair: 1/3 token per character plus FIRST_OVERHEAD.

The rate (tokens per JSON character) is the highest seen between a
conversation's consecutive bills, plus 5%. It is learned only within a
conversation: between two different conversations the difference says
nothing about the cost of characters. A batch shares one client across
runs and agents, so this is what keeps estimates honest there. Any
undercount is absorbed by the unused output part of the hold, and shows
up as ledger overshoot if it ever is not.

Thinking
--------
thinking_budget 0 sends reasoning {"enabled": false}; otherwise
reasoning {"max_tokens": budget}. Reasoning tokens come back in
usage.completion_tokens_details.reasoning_tokens and are split out as
in VLLMClient.
"""

from __future__ import annotations

import json
import os
import threading
from collections import deque
from collections.abc import Sequence
from typing import Any

from .base import Message, ToolSpec
from .vllm import VLLMClient, _declarations, _overhead_key, _to_openai

BASE_URL = "https://openrouter.ai/api"
START_RATE = 1 / 3  # tokens per character before any increment is seen
FIRST_OVERHEAD = 512  # hidden prompt tokens assumed for an unseen pair
MARGIN = 1.05  # on the learned rate
MIN_STEP_CHARS = 200  # increments smaller than this are too noisy to learn from
MAX_RATE = 1.0  # an increment costing more than this per character is noise
RECENT = 512  # billed prompts kept as anchors


def _chars(messages: list[dict], tools: list[dict]) -> int:
    return len(json.dumps(messages, ensure_ascii=False)) + (
        len(json.dumps(tools, ensure_ascii=False)) if tools else 0
    )


class OpenRouterClient(VLLMClient):
    def __init__(
        self,
        model: str | None = None,
        api_key: str | None = None,
        *,
        provider: str | None = None,
        base_url: str = BASE_URL,
        **kwargs: Any,
    ) -> None:
        try:
            from dotenv import load_dotenv

            load_dotenv()
        except ImportError:  # pragma: no cover
            pass
        model = model or os.environ.get("OPENROUTER_MODEL") or None
        if not model:
            raise RuntimeError("name a model: --model or OPENROUTER_MODEL")
        key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise RuntimeError("set OPENROUTER_API_KEY")
        self.provider = provider or os.environ.get("OPENROUTER_PROVIDER") or None
        self._rate: float | None = None  # learned tokens per character
        # recent bills: (pair key, messages JSON, chars, billed prompt)
        self._recent: deque[tuple[str, str, int, int]] = deque(maxlen=RECENT)
        # system prompt + tool set -> (chars, billed prompt) of its shortest
        self._base: dict[str, tuple[int, int]] = {}
        self._rate_lock = threading.Lock()
        super().__init__(model=model, base_url=base_url, api_key=key, **kwargs)

    def _model_card(self, name: str | None) -> dict[str, Any]:
        card = super()._model_card(name)
        if "max_model_len" not in card and card.get("context_length"):
            card = {**card, "max_model_len": card["context_length"]}
        return card

    @staticmethod
    def _template_kwargs(thinking_budget: int) -> dict[str, Any]:
        if thinking_budget == 0:
            return {"reasoning": {"enabled": False}}
        return {"reasoning": {"max_tokens": thinking_budget}}

    def _request(self, method: str, path: str, body: dict | None = None) -> dict:
        if path == "/v1/chat/completions" and body is not None:
            body = {**body, "usage": {"include": True}}
            if self.provider:
                body["provider"] = {
                    "order": [self.provider],
                    "allow_fallbacks": False,
                    "require_parameters": True,
                }
        return super()._request(method, path, body)

    # -- prompt estimates ------------------------------------------------

    def _prefix_anchor(self, key: str, msgs_json: str) -> tuple[int, int] | None:
        """(chars, billed prompt) of the longest billed prompt this one
        extends. Caller holds the lock."""
        best = None
        for k, mj, chars, tokens in self._recent:
            if k == key and msgs_json.startswith(mj[:-1]):  # mj ends in "]"
                if best is None or chars > best[0]:
                    best = (chars, tokens)
        return best

    def count_tokens(
        self, messages: Sequence[Message], tools: Sequence[ToolSpec] = ()
    ) -> int:
        msgs, decl = _to_openai(messages), _declarations(tools)
        msgs_json, chars = json.dumps(msgs, ensure_ascii=False), _chars(msgs, decl)
        key = _overhead_key(msgs, decl)
        with self._rate_lock:
            anchor = self._prefix_anchor(key, msgs_json) or self._base.get(key)
            rate = self._rate
        if anchor is None:
            return int(chars * max(rate or 0, START_RATE)) + FIRST_OVERHEAD
        a_chars, a_tokens = anchor
        step = (rate if rate is not None else START_RATE) * MARGIN
        return max(int(a_tokens + (chars - a_chars) * step), int(chars * 0.1)) + 8

    def calibrate(
        self,
        messages: Sequence[Message],
        tools: Sequence[ToolSpec],
        prompt_tokens: int,
    ) -> None:
        if prompt_tokens <= 0:
            return
        msgs, decl = _to_openai(messages), _declarations(tools)
        msgs_json, chars = json.dumps(msgs, ensure_ascii=False), _chars(msgs, decl)
        key = _overhead_key(msgs, decl)
        with self._rate_lock:
            prev = self._prefix_anchor(key, msgs_json)
            if prev is not None and chars - prev[0] >= MIN_STEP_CHARS:
                observed = (prompt_tokens - prev[1]) / (chars - prev[0])
                if 0 < observed <= MAX_RATE:
                    self._rate = max(self._rate or 0.0, observed)
            base = self._base.get(key)
            if base is None or chars < base[0]:
                self._base[key] = (chars, prompt_tokens)
            self._recent.append((key, msgs_json, chars, prompt_tokens))

    def _tokenize_text(self, text: str) -> int:
        # only used when usage lacks reasoning_tokens; OpenRouter reports it
        with self._rate_lock:
            rate = self._rate or START_RATE
        return int(len(text) * rate) + 1 if text else 0
