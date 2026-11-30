"""VLLMClient against a fake vLLM server (stdlib http.server, no GPU).

The fake implements the three endpoints the client uses: /v1/models,
/tokenize and /v1/chat/completions. Its prompt count is the same function
for both, as a real server's is, so the meter must see zero overshoot.
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from dop.agent import conversation, react
from dop.clients.base import Message, ToolSpec
from dop.clients.vllm import VLLMClient, VLLMError, _to_openai
from dop.meter import BudgetLedger, MeteredClient
from dop.tasks.base import Tool


def fake_prompt_count(body: dict) -> int:
    """Stand-in chat template: a token per whitespace word of every message
    and tool declaration, plus framing."""
    text = json.dumps(body.get("messages", [])) + json.dumps(body.get("tools", []))
    thinking_on = (body.get("chat_template_kwargs") or {}).get("enable_thinking", True)
    return len(text.split()) + 5 + (3 if thinking_on else 0)


class FakeVLLM:
    def __init__(self) -> None:
        self.requests: list[tuple[str, dict]] = []
        self.replies: list[dict] = []  # message dicts, popped per completion
        self.fail_next: list[int] = []  # HTTP codes to fail with first
        self.reasoning_tokens_in_usage = True
        self.billed = 0  # sum of every usage total this server reported
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code: int, obj: dict) -> None:
                data = json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                fake.requests.append((self.path, {}))
                self._send(
                    200, {"data": [{"id": "fake/model-1", "max_model_len": 16384}]}
                )

            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(n) or b"{}")
                fake.requests.append((self.path, body))
                if fake.fail_next:
                    return self._send(fake.fail_next.pop(0), {"error": "busy"})
                if self.path == "/tokenize":
                    if "prompt" in body:
                        count = len(body["prompt"].split())
                    else:
                        count = fake_prompt_count(body)
                    return self._send(200, {"count": count})
                reply = fake.replies.pop(0)
                reasoning = reply.get("reasoning_content") or ""
                visible = len((reply.get("content") or "").split())
                visible += len(json.dumps(reply.get("tool_calls") or []).split())
                think = len(reasoning.split())
                usage = {
                    "prompt_tokens": fake_prompt_count(body),
                    "completion_tokens": visible + think,
                }
                fake.billed += usage["prompt_tokens"] + usage["completion_tokens"]
                if fake.reasoning_tokens_in_usage:
                    usage["completion_tokens_details"] = {"reasoning_tokens": think}
                self._send(
                    200,
                    {
                        "model": body["model"],
                        "choices": [
                            {
                                "message": {"role": "assistant", **reply},
                                "finish_reason": "tool_calls"
                                if reply.get("tool_calls")
                                else "stop",
                            }
                        ],
                        "usage": usage,
                    },
                )

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def completions(self) -> list[dict]:
        return [b for p, b in self.requests if p == "/v1/chat/completions"]


def call(name: str, args: dict, cid: str = "c1", reasoning: str = "") -> dict:
    d = {
        "content": None,
        "tool_calls": [
            {
                "id": cid,
                "type": "function",
                "function": {"name": name, "arguments": json.dumps(args)},
            }
        ],
    }
    if reasoning:
        d["reasoning_content"] = reasoning
    return d


@pytest.fixture(autouse=True)
def no_dotenv_config(monkeypatch):
    """Keep the real server's settings in .env out of these tests: the
    client loads .env, which never overrides a variable already set, so
    setting each to empty makes it count as unset."""
    for var in ("VLLM_BASE_URL", "VLLM_API_KEY", "VLLM_MODEL", "VLLM_CONTEXT_WINDOW"):
        monkeypatch.setenv(var, "")


@pytest.fixture
def fake():
    f = FakeVLLM()
    yield f
    f.server.shutdown()


@pytest.fixture
def client(fake):
    return VLLMClient(base_url=fake.url + "/v1", retry_initial_delay=0.0)


ECHO = ToolSpec(
    "echo",
    "Echo text back.",
    {"type": "object", "properties": {"text": {"type": "string"}}},
)


def test_model_defaults_to_first_served(client):
    assert client.model == "fake/model-1"
    assert client.context_window == 16384
    assert not client.base_url.endswith("/v1")


def test_tool_call_and_usage_split(fake, client):
    fake.replies.append(call("echo", {"text": "hi"}, reasoning="let me think a bit"))
    resp = client.generate(
        [Message("user", "say hi")],
        max_output_tokens=100,
        thinking_budget=50,
        tools=[ECHO],
    )
    assert resp.tool_call.name == "echo"
    assert resp.tool_call.args == {"text": "hi"}
    assert resp.usage.thinking_tokens == 5
    body = fake.completions()[0]
    assert body["max_tokens"] == 150, "thinking budget rides on top of output"
    assert body["tool_choice"] == "required"
    assert "chat_template_kwargs" not in body


def test_reasoning_counted_by_tokenize_when_usage_lacks_it(fake, client):
    fake.reasoning_tokens_in_usage = False
    fake.replies.append(call("echo", {"text": "x"}, reasoning="one two three"))
    resp = client.generate(
        [Message("user", "go")], max_output_tokens=64, thinking_budget=32, tools=[ECHO]
    )
    assert resp.usage.thinking_tokens == 3
    total = resp.raw["usage"]["completion_tokens"] + resp.raw["usage"]["prompt_tokens"]
    assert resp.usage.total == total, "split must preserve the billed total"


def test_zero_thinking_budget_disables_thinking(fake, client):
    fake.replies.append({"content": "plain"})
    client.generate([Message("user", "go")], max_output_tokens=10)
    body = fake.completions()[0]
    assert body["chat_template_kwargs"] == {"enable_thinking": False}


def test_single_allowed_tool_is_named(fake, client):
    fake.replies.append(call("submit", {"answer": "42"}))
    submit = ToolSpec("submit", "Submit.", {"type": "object", "properties": {}})
    client.generate(
        [Message("user", "go")],
        max_output_tokens=10,
        tools=[ECHO, submit],
        tool_choice=["submit"],
    )
    body = fake.completions()[0]
    assert body["tool_choice"] == {"type": "function", "function": {"name": "submit"}}
    assert len(body["tools"]) == 2, "declarations kept, so the prompt is unchanged"


def test_tool_results_link_to_their_call():
    msgs = [
        Message("system", "sys"),
        Message("user", "task"),
        Message(
            "assistant",
            "",
            replay=call("echo", {"text": "a"}, cid="abc") | {"role": "assistant"},
        ),
        Message("tool", "a", name="echo"),
    ]
    out = _to_openai(msgs)
    assert out[3] == {"role": "tool", "tool_call_id": "abc", "content": "a"}


def test_retries_transient_errors(fake, client):
    fake.fail_next = [503, 429]
    fake.replies.append({"content": "ok"})
    resp = client.generate([Message("user", "go")], max_output_tokens=10)
    assert resp.text == "ok"


def test_client_errors_are_not_retried(fake, client):
    fake.fail_next = [400]
    with pytest.raises(VLLMError) as e:
        client.generate([Message("user", "go")], max_output_tokens=10)
    assert e.value.status == 400
    assert len(fake.completions()) == 1


def test_metered_react_loop_is_exact(fake, client):
    """A full agent loop through the meter: the server bills exactly what
    /tokenize predicted, so the ledger sees no overshoot and its total is
    the sum of server-reported usage."""
    fake.replies += [
        call("echo", {"text": "probe"}, cid="c1", reasoning="first I check"),
        call("submit", {"answer": "done"}, cid="c2", reasoning="now answer"),
    ]

    echo = Tool(
        ECHO.name,
        ECHO.description,
        ECHO.parameters,
        run=lambda args: args.get("text", ""),
    )

    ledger = BudgetLedger(50_000)
    mc = MeteredClient(
        client, ledger, default_max_output_tokens=256, thinking_budget=128
    )
    r = react(mc, conversation("", "Echo something, then submit."), [echo])
    assert r.answer == "done"
    assert ledger.overshoot == 0
    assert ledger.spent == fake.billed
    assert ledger.calls == 2
    assert ledger.held == 0
    second = fake.completions()[1]["messages"]
    assert second[-1] == {"role": "tool", "tool_call_id": "c1", "content": "probe"}


def test_unknown_model_name_is_an_error(fake):
    with pytest.raises(RuntimeError, match="not other/model"):
        VLLMClient(model="other/model", base_url=fake.url)
