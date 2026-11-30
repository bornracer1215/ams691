"""vLLM client, over vLLM's OpenAI-compatible server.

Serve:    vllm serve <model> --enable-auto-tool-choice \
              --tool-call-parser <parser for the model> \
              [--reasoning-parser <parser>]        # reasoning models only
Config:   VLLM_BASE_URL (default http://localhost:8000), VLLM_API_KEY if the
          server was started with --api-key, VLLM_MODEL (default: the first
          model the server lists), VLLM_CONTEXT_WINDOW (default: the
          server's max_model_len). All may also go in .env at the repo root.

Only the standard library is used, so this adds no dependency.

Prompt estimates are exact
--------------------------
vLLM's /tokenize endpoint applies the served model's own chat template to
the same messages and tool declarations we send, and returns the prompt
length the server will bill. So count_tokens is exact, not an estimate,
and ledger.overshoot should stay 0. calibrate() still records any
difference the server reports, as a safety margin, should a template
render differently between the two endpoints.

Thinking tokens
---------------
With a --reasoning-parser, a reasoning model's hidden reasoning comes back
as `reasoning_content` (or `reasoning`, in newer vLLM), separate from the
visible answer, but OpenAI-style usage counts both inside
completion_tokens. We split them: thinking_tokens is the reasoning's
token count (from usage.completion_tokens_details.reasoning_tokens when
the server reports it, else by tokenizing the reasoning text), and
completion_tokens is the rest. The total is exactly the server's billed
total either way.

vLLM cannot cap reasoning length the way Gemini's thinking_budget does.
Like the Gemini client, generate() sends max_tokens = max_output_tokens +
thinking_budget, so the meter's reservation (prompt + max output +
thinking budget) stays an exact upper bound and the cap always holds; but
reasoning can crowd out the visible answer, so watch finish_reason for
"length". With thinking_budget=0 we pass chat_template_kwargs
{"enable_thinking": false}, which turns reasoning off for Qwen3-style
templates and is ignored by templates without the switch. As with Gemini,
thinking_budget must be identical across all four topologies.

Tools
-----
Declared natively. tool_choice is "required" (every reply must be a call),
or the named function when exactly one name is allowed. With several
allowed names the declarations are narrowed to those, which only shortens
the prompt, so the reservation stays an upper bound. vLLM's tool parser
needs the server flags above; without --enable-auto-tool-choice the
server rejects tool_choice.

Assistant turns are replayed exactly as the server returned them, so tool
call ids stay stable, and each tool result is linked to the id of the
call it answers.
"""

from __future__ import annotations

import json
import os
import random
import threading
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Sequence
from typing import Any

from .base import Message, Response, ToolCall, ToolSpec, Usage

# Retried: rate limits, overload and transient server errors. None bill
# tokens, so a retry never double-charges.
RETRY_STATUS_CODES = (408, 429, 500, 502, 503, 504)

DEFAULT_BASE_URL = "http://localhost:8000"


class VLLMError(RuntimeError):
    def __init__(self, status: int | None, body: str) -> None:
        self.status = status
        self.body = body
        super().__init__(f"vLLM request failed (HTTP {status}): {body[:500]}")


def _to_openai(messages: Sequence[Message]) -> list[dict[str, Any]]:
    """Map our messages onto OpenAI chat messages.

    A tool result carries the id of the most recent assistant tool call,
    which is the one it answers: the agent loop appends each result right
    after its call."""
    out: list[dict[str, Any]] = []
    last_call_id: str | None = None
    for m in messages:
        if m.role == "assistant":
            if isinstance(m.replay, dict):
                msg = m.replay
            else:
                msg = {"role": "assistant", "content": m.content or ""}
                if m.tool_call:
                    msg["content"] = m.content or None
                    msg["tool_calls"] = [
                        {
                            "id": m.tool_call.id or f"call_{len(out)}",
                            "type": "function",
                            "function": {
                                "name": m.tool_call.name,
                                "arguments": json.dumps(m.tool_call.args),
                            },
                        }
                    ]
            calls = msg.get("tool_calls") or []
            last_call_id = calls[0]["id"] if calls else None
            out.append(msg)
        elif m.role == "tool":
            out.append(
                {
                    "role": "tool",
                    "tool_call_id": last_call_id or "call_0",
                    "content": m.content,
                }
            )
            last_call_id = None
        else:
            out.append({"role": m.role, "content": m.content})
    return out


def _declarations(tools: Sequence[ToolSpec]) -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters,
            },
        }
        for t in tools
    ]


def _overhead_key(messages: list[dict], tools: list[dict]) -> str:
    system = [m["content"] for m in messages if m.get("role") == "system"]
    return json.dumps([system, tools], sort_keys=True)


class VLLMClient:
    def __init__(
        self,
        model: str | None = None,
        base_url: str | None = None,
        api_key: str | None = None,
        *,
        timeout: float = 600.0,
        retry_attempts: int = 8,
        retry_initial_delay: float = 2.0,
        retry_max_delay: float = 90.0,
    ) -> None:
        try:
            from dotenv import load_dotenv

            load_dotenv()  # real environment variables win over .env
        except ImportError:  # pragma: no cover
            pass
        base = base_url or os.environ.get("VLLM_BASE_URL") or DEFAULT_BASE_URL
        base = base.rstrip("/")
        if base.endswith("/v1"):
            base = base[: -len("/v1")]
        self.base_url = base
        self.api_key = api_key or os.environ.get("VLLM_API_KEY")
        self.timeout = timeout
        self.retry_attempts = retry_attempts
        self.retry_initial_delay = retry_initial_delay
        self.retry_max_delay = retry_max_delay
        card = self._model_card(model or os.environ.get("VLLM_MODEL") or None)
        self.model = card["id"]
        # --max-model-len: prompt + max_tokens of one call must fit in it;
        # the agent loop forces an answer before a conversation outgrows it
        window = os.environ.get("VLLM_CONTEXT_WINDOW") or card.get("max_model_len")
        self.context_window: int | None = int(window) if window else None
        # measured extra prompt tokens the server bills beyond /tokenize,
        # by system prompt + tool set; expected to be 0
        self._overhead: dict[str, int] = {}
        self._lock = threading.Lock()

    # -- http --------------------------------------------------------------

    def _request(self, method: str, path: str, body: dict | None = None) -> dict:
        data = None if body is None else json.dumps(body).encode()
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        delay = self.retry_initial_delay
        for attempt in range(1, self.retry_attempts + 1):
            req = urllib.request.Request(
                self.base_url + path, data=data, headers=headers, method=method
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return json.loads(resp.read().decode())
            except urllib.error.HTTPError as e:
                text = e.read().decode(errors="replace")
                if e.code not in RETRY_STATUS_CODES or attempt == self.retry_attempts:
                    raise VLLMError(e.code, text) from None
            except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
                if attempt == self.retry_attempts:
                    raise VLLMError(None, f"cannot reach {self.base_url}: {e}") from e
            time.sleep(delay * (0.5 + random.random()))
            delay = min(delay * 2, self.retry_max_delay)
        raise AssertionError("unreachable")  # pragma: no cover

    def _model_card(self, name: str | None) -> dict[str, Any]:
        """The served model named `name`, or the first one served."""
        models = self._request("GET", "/v1/models").get("data") or []
        if not models:
            raise RuntimeError(f"vLLM at {self.base_url} serves no models")
        if name is None:
            return models[0]
        for m in models:
            if m.get("id") == name:
                return m
        served = ", ".join(m.get("id", "?") for m in models)
        raise RuntimeError(f"vLLM at {self.base_url} serves {served}, not {name}")

    @staticmethod
    def _template_kwargs(thinking_budget: int) -> dict[str, Any]:
        if thinking_budget == 0:
            return {"chat_template_kwargs": {"enable_thinking": False}}
        return {}

    # -- prompt estimates ------------------------------------------------

    def _tokenize(
        self, messages: list[dict], tools: list[dict], thinking_budget: int
    ) -> int:
        body: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "add_generation_prompt": True,
            **self._template_kwargs(thinking_budget),
        }
        if tools:
            body["tools"] = tools
        return int(self._request("POST", "/tokenize", body)["count"])

    def _tokenize_text(self, text: str) -> int:
        if not text:
            return 0
        body = {"model": self.model, "prompt": text, "add_special_tokens": False}
        return int(self._request("POST", "/tokenize", body)["count"])

    # The protocol's count_tokens has no thinking_budget argument, but the
    # template switch changes the prompt. The meter passes the same budget
    # to every call of a run, so it is remembered from generate().
    _thinking_budget: int | None = None

    def count_tokens(
        self, messages: Sequence[Message], tools: Sequence[ToolSpec] = ()
    ) -> int:
        msgs, decl = _to_openai(messages), _declarations(tools)
        # unknown budget: count with thinking on, the longer template when
        # the two differ, so the hold never understates the prompt
        budget = self._thinking_budget if self._thinking_budget is not None else 1
        total = self._tokenize(msgs, decl, budget)
        with self._lock:
            return total + self._overhead.get(_overhead_key(msgs, decl), 0)

    def calibrate(
        self,
        messages: Sequence[Message],
        tools: Sequence[ToolSpec],
        prompt_tokens: int,
    ) -> None:
        """Record any prompt tokens the server billed beyond /tokenize, once
        per system prompt + tool set. Expected to be 0."""
        msgs, decl = _to_openai(messages), _declarations(tools)
        key = _overhead_key(msgs, decl)
        with self._lock:
            if key in self._overhead:
                return
        budget = self._thinking_budget if self._thinking_budget is not None else 1
        extra = max(prompt_tokens - self._tokenize(msgs, decl, budget), 0)
        with self._lock:
            self._overhead.setdefault(key, extra)

    # -- calls -----------------------------------------------------------

    def generate(
        self,
        messages: Sequence[Message],
        *,
        max_output_tokens: int,
        temperature: float | None = None,  # None: the server's default
        thinking_budget: int = 0,
        seed: int | None = None,
        tools: Sequence[ToolSpec] = (),
        tool_choice: Sequence[str] | None = None,
    ) -> Response:
        self._thinking_budget = thinking_budget
        msgs = _to_openai(messages)
        offered = list(tools)
        body: dict[str, Any] = {
            "model": self.model,
            "messages": msgs,
            # vLLM counts reasoning inside max_tokens; ours means visible
            # output, and the meter reserves thinking separately
            "max_tokens": max_output_tokens + thinking_budget,
            **self._template_kwargs(thinking_budget),
        }
        if temperature is not None:
            body["temperature"] = temperature
        if seed is not None:
            body["seed"] = seed
        if offered:
            choice: Any = "required"
            if tool_choice:
                allowed = list(tool_choice)
                if len(allowed) == 1:
                    choice = {"type": "function", "function": {"name": allowed[0]}}
                else:
                    offered = [t for t in offered if t.name in allowed]
            body["tools"] = _declarations(offered)
            body["tool_choice"] = choice

        resp = self._request("POST", "/v1/chat/completions", body)

        choice0 = (resp.get("choices") or [{}])[0]
        msg = choice0.get("message") or {}
        finish = choice0.get("finish_reason") or "stop"
        text = msg.get("content") or ""
        reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""

        tool_call = None
        calls = msg.get("tool_calls") or []
        if calls:
            fn = calls[0].get("function") or {}
            try:
                args = json.loads(fn.get("arguments") or "{}")
            except json.JSONDecodeError:
                args = None
            if fn.get("name") and isinstance(args, dict):
                call_id = calls[0].get("id") or f"call_{uuid.uuid4().hex[:12]}"
                tool_call = ToolCall(fn["name"], args, id=call_id)

        u = resp.get("usage") or {}
        prompt = int(u.get("prompt_tokens") or 0)
        completion = int(u.get("completion_tokens") or 0)
        details = u.get("completion_tokens_details") or {}
        thinking = details.get("reasoning_tokens")
        if thinking is None:
            thinking = self._tokenize_text(reasoning) if reasoning else 0
        thinking = min(int(thinking), completion)
        usage = Usage(
            prompt_tokens=prompt,
            completion_tokens=completion - thinking,
            thinking_tokens=thinking,
        )

        # what goes back on later turns: the visible reply and the call,
        # in the server's own form; reasoning is dropped, as chat templates
        # of reasoning models do for earlier turns
        replay: dict[str, Any] = {"role": "assistant", "content": text or None}
        if tool_call is not None:
            replay["tool_calls"] = [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.name,
                        "arguments": json.dumps(tool_call.args),
                    },
                }
            ]
        elif not text:
            replay["content"] = ""

        return Response(
            text=text,
            usage=usage,
            model=resp.get("model") or self.model,
            finish_reason=finish,
            tool_call=tool_call,
            replay=replay,
            raw=resp,
        )
