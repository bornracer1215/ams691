"""The ReAct loop that every agent in every topology runs.

Topologies differ only in how many agents they run, what each is told
(its role text) and which tools it gets. The protocol below, the step
limit and the forced final answer are the same for every agent, so they
cannot differ by topology.

Protocol: tools are declared to the model natively and every reply must
call exactly one (the client sets function calling to "any"). An agent
answers by calling `submit`, which ends its work. Tools described only
as text in the prompt made Gemini attempt native calls anyway and fail
(MALFORMED_FUNCTION_CALL), so there is no text protocol.

Forced final answer: before each step the loop checks that the budget
covers that step plus one more. If it does not, or the agent has used
max_steps, it is told to answer now and may call only `submit`. An agent
that never submits has no answer, and its run scores 0.

Context window: when the model's context window is known (a vLLM
server's --max-model-len; Gemini's is far beyond any cap), the same rule
applies to it. A step is taken only if the forced answer after it would
still fit in the window, so a conversation that outgrows the window ends
in a forced answer, as at the budget, rather than a rejected call. The
rule is the same for every agent in every topology, so it cannot differ
by topology, but it is a second limit next to the cap: report it, and
check traces for halts with reason "context_window".
"""

from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from .clients.base import Message, ToolCall, ToolSpec
from .meter import BudgetExhausted, MeteredClient
from .tasks.base import Tool

MAX_STEPS = 20

# Headroom kept for the forced final answer beyond 2x the next step's
# reservation: the step's reply and tool output both land in the final
# call's prompt.
FINAL_MARGIN = 2048

PROTOCOL = """You work in turns. In each turn, call exactly one of your functions; its result comes back in the next message. When you are done, call submit with your final answer, which ends your work.

Only the submitted answer is kept, so it must be complete on its own and follow any output format the task asks for. If your budget runs low you will be asked to submit immediately."""

NUDGE = "Your reply did not call a function. Call exactly one of your functions."

FORCE_FINAL = "You are out of budget. Call submit now with your final answer."

SUBMITTED = "Answer received."  # submit's result, if the conversation goes on


def submit_tool(answer: dict[str, Any] | None = None) -> ToolSpec:
    """The function an agent answers with. `answer` is the JSON schema of
    its one argument; a plain string unless the caller constrains it, as
    the USC judge does with an enum of response numbers."""
    return ToolSpec(
        "submit",
        "Submit your final answer. This ends your work.",
        {
            "type": "object",
            "properties": {
                "answer": answer
                or {"type": "string", "description": "Your complete final answer."}
            },
            "required": ["answer"],
        },
    )


SUBMIT = submit_tool()


@dataclass
class AgentResult:
    answer: str | None  # None: the agent never submitted one
    source: str  # "final" | "forced" | "none"
    steps: int  # model calls made
    messages: list[Message]  # the whole conversation, to continue it later
    submits_rejected: int = 0  # by submit_guard

    @property
    def halted(self) -> bool:
        """Ran out of budget or steps instead of submitting on its own."""
        return self.source != "final"


def system_prompt(role: str) -> str:
    return f"{role}\n\n{PROTOCOL}" if role else PROTOCOL


def conversation(role: str, prompt: str) -> list[Message]:
    """A fresh conversation: system prompt, then the task as the user turn.

    Task prompts must not contradict the protocol: a one-shot order like
    "DO NOT include any text outside the code block" in the user turn
    wins over the system prompt, and the agent never calls a tool."""
    return [Message("system", system_prompt(role)), Message("user", prompt)]


def react(
    client: MeteredClient,
    messages: Sequence[Message],
    tools: Sequence[Tool] = (),
    *,
    submit: ToolSpec = SUBMIT,
    max_steps: int | None = None,
    submit_guard: Callable[[ToolCall], str | None] | None = None,
) -> AgentResult:
    """Run one agent until it submits, runs out of steps, or runs out of
    budget. `messages` is a conversation() or a previous result's
    messages plus a new user turn. Never raises BudgetExhausted.

    `submit_guard`, if given, sees each voluntary submit and may reject it
    by returning a reason, which the agent gets as the call's result; the
    call was charged like any other. The forced final answer is never
    rejected: the agent has no budget or steps left to act on a reason.
    Rejections are traced as submit_rejected and counted in the result."""
    if max_steps is None:
        max_steps = getattr(client, "max_steps", None) or MAX_STEPS
    messages = list(messages)
    declared: list[ToolSpec] = [*tools, submit]
    by_name = {t.name: t for t in tools}
    window = client.context_window
    steps = 0
    rejected = 0
    try:
        while steps < max_steps:
            need = client.estimate(messages, declared)
            if client.ledger.remaining < 2 * need + FINAL_MARGIN:
                break
            # the forced answer after this step holds this step's prompt,
            # its reply and its tool output
            if (
                window
                and need + client.default_max_output_tokens + FINAL_MARGIN > window
            ):
                if client.trace is not None:
                    client.trace.halt(
                        agent_id=client.agent_id,
                        requested=need,
                        remaining=window,
                        reason="context_window",
                    )
                break
            resp = client.generate(messages, tools=declared, step=f"react:{steps}")
            steps += 1
            messages.append(resp.message())
            call = resp.tool_call
            if call is None:
                messages.append(Message("user", NUDGE))
            elif call.name == submit.name:
                reason = submit_guard(call) if submit_guard else None
                if reason is not None:
                    rejected += 1
                    if client.trace is not None:
                        client.trace.submit_rejected(
                            agent_id=client.agent_id, reason=reason
                        )
                    messages.append(Message("tool", reason, name=submit.name))
                    continue
                messages.append(Message("tool", SUBMITTED, name=submit.name))
                return AgentResult(_answer(call), "final", steps, messages, rejected)
            elif call.name not in by_name:
                error = f"error: no function named {call.name}"
                messages.append(Message("tool", error, name=call.name))
            else:
                output = _call(client, by_name[call.name], call)
                messages.append(Message("tool", output, name=call.name))

        if steps >= max_steps and client.trace is not None:
            client.trace.halt(
                agent_id=client.agent_id,
                requested=steps,
                remaining=max_steps,
                reason="step_limit",
            )
        messages.append(Message("user", FORCE_FINAL))
        if window and client.estimate(messages, declared) > window:
            if client.trace is not None:
                client.trace.halt(
                    agent_id=client.agent_id,
                    requested=client.estimate(messages, declared),
                    remaining=window,
                    reason="context_window",
                )
            return AgentResult(None, "none", steps, messages, rejected)
        resp = client.generate(
            messages, tools=declared, tool_choice=[submit.name], step="react:forced"
        )
        steps += 1
        messages.append(resp.message())
        call = resp.tool_call
        if call is not None and call.name == submit.name:
            messages.append(Message("tool", SUBMITTED, name=submit.name))
            return AgentResult(_answer(call), "forced", steps, messages, rejected)
        return AgentResult(None, "none", steps, messages, rejected)
    except BudgetExhausted as e:
        if client.trace is not None:
            client.trace.halt(
                agent_id=client.agent_id, requested=e.requested, remaining=e.remaining
            )
        return AgentResult(None, "none", steps, messages, rejected)


def _answer(call: ToolCall) -> str | None:
    answer = call.args.get("answer")
    return None if answer is None else str(answer)


def _call(client: MeteredClient, tool: Tool, call: ToolCall) -> str:
    t0 = time.monotonic()
    try:
        output, ok = tool.run(call.args), True
    except Exception as e:  # a broken call is the agent's problem to work around
        output, ok = f"error: {type(e).__name__}: {e}", False
    if client.trace is not None:
        client.trace.tool(
            agent_id=client.agent_id,
            tool=tool.name,
            ok=ok,
            output_chars=len(output),
            latency_s=round(time.monotonic() - t0, 3),
        )
    return output
