"""OpenRouterClient against the fake OpenAI-style server of test_vllm."""

import pytest
from test_vllm import ECHO, FakeVLLM, call

from dop.agent import conversation, react
from dop.clients.base import Message
from dop.clients.openrouter import FIRST_OVERHEAD, START_RATE, OpenRouterClient
from dop.meter import BudgetLedger, MeteredClient
from dop.tasks.base import Tool


@pytest.fixture(autouse=True)
def no_dotenv_config(monkeypatch):
    for var in ("OPENROUTER_MODEL", "OPENROUTER_PROVIDER", "VLLM_CONTEXT_WINDOW"):
        monkeypatch.setenv(var, "")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")


@pytest.fixture
def fake():
    f = FakeVLLM()
    yield f
    f.server.shutdown()


def make(fake, **kw):
    return OpenRouterClient(
        "fake/model-1", base_url=fake.url, retry_initial_delay=0.0, **kw
    )


def test_pins_the_provider_and_turns_reasoning_off(fake):
    fake.replies.append(call("echo", {"text": "hi"}))
    client = make(fake, provider="deepinfra/fp8")
    client.generate([Message("user", "hi")], max_output_tokens=50, tools=[ECHO])
    body = fake.completions()[0]
    assert body["provider"] == {
        "order": ["deepinfra/fp8"],
        "allow_fallbacks": False,
        "require_parameters": True,
    }
    assert body["reasoning"] == {"enabled": False}
    assert body["usage"] == {"include": True}
    assert "chat_template_kwargs" not in body


def test_thinking_budget_caps_reasoning(fake):
    fake.replies.append(call("echo", {"text": "hi"}))
    make(fake).generate(
        [Message("user", "hi")], max_output_tokens=50, thinking_budget=256
    )
    body = fake.completions()[0]
    assert body["reasoning"] == {"max_tokens": 256}
    assert "provider" not in body  # no pin unless asked


def test_estimates_track_a_growing_conversation(fake):
    client = make(fake)
    msgs = [Message("system", "be brief"), Message("user", "say hi " * 50)]
    assert client.count_tokens(msgs, [ECHO]) >= FIRST_OVERHEAD  # unseen: generous
    errors = []
    for i in range(4):
        est = client.count_tokens(msgs, [ECHO])  # before this prompt is billed
        fake.replies.append(call("echo", {"text": "hi"}, f"c{i}"))
        resp = client.generate(msgs, max_output_tokens=50, tools=[ECHO])
        client.calibrate(msgs, [ECHO], resp.usage.prompt_tokens)
        if i >= 2:  # anchored, and the rate learned from one increment
            errors.append(est - resp.usage.prompt_tokens)
        msgs = [*msgs, resp.message(), Message("tool", "x " * 120, name="echo")]
    assert all(0 <= e < 30 for e in errors), errors
    assert client._rate is not None and 0 < client._rate < START_RATE


def test_metered_react_loop_never_overshoots(fake):
    fake.replies += [call("echo", {"text": "a"}, "c1"), call("submit", {"answer": "x"})]
    client = make(fake)
    ledger = BudgetLedger(cap=20_000)
    metered = MeteredClient(client, ledger, default_max_output_tokens=100)
    tool = Tool(ECHO.name, ECHO.description, ECHO.parameters, lambda a: a["text"])
    result = react(metered, conversation("", "go"), [tool])
    assert result.answer == "x"
    assert ledger.spent == fake.billed
    assert ledger.overshoot == 0


def test_needs_a_model_and_a_key(fake, monkeypatch):
    with pytest.raises(RuntimeError, match="model"):
        OpenRouterClient(base_url=fake.url)
    monkeypatch.setenv("OPENROUTER_API_KEY", "")
    with pytest.raises(RuntimeError, match="OPENROUTER_API_KEY"):
        OpenRouterClient("fake/model-1", base_url=fake.url)
