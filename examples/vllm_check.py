"""Check a vLLM server is set up for this project, in three calls.

    VLLM_BASE_URL=http://host:8000 python examples/vllm_check.py

Checks: the server answers and names its model; native tool calling works
(needs --enable-auto-tool-choice and a --tool-call-parser); /tokenize's
prompt count matches the billed prompt exactly, so the meter's
reservations are exact; and whether the model emits separate reasoning
(needs --reasoning-parser).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dop.agent import SUBMIT, conversation
from dop.clients.vllm import VLLMClient, VLLMError
from dop.meter import BudgetLedger, MeteredClient


def main() -> int:
    try:
        llm = VLLMClient(retry_attempts=2)
    except VLLMError as e:
        print(f"FAIL  cannot reach server: {e}")
        return 1
    print(f"ok    server {llm.base_url}, model {llm.model}")

    msgs = conversation("", "What is 17 * 3? Submit just the number.")
    for budget in (0, 512):
        ledger = BudgetLedger(100_000)
        mc = MeteredClient(
            llm, ledger, default_max_output_tokens=512, thinking_budget=budget
        )
        label = f"thinking_budget={budget}"
        try:
            resp = mc.generate(msgs, tools=[SUBMIT])
            # after the call, so the client knows this run's thinking budget
            est = llm.count_tokens(msgs, [SUBMIT])
        except VLLMError as e:
            print(f"FAIL  {label}: {e}")
            if "tool" in e.body.lower():
                print(
                    "      start vllm with --enable-auto-tool-choice "
                    "--tool-call-parser <parser>"
                )
            return 1
        u = resp.usage
        call = resp.tool_call
        print(
            f"--    {label}: finish={resp.finish_reason} prompt={u.prompt_tokens} "
            f"completion={u.completion_tokens} thinking={u.thinking_tokens}"
        )
        if call is None or call.name != "submit":
            print(f"FAIL  no submit call; text was {resp.text[:200]!r}")
            return 1
        print(f"ok    tool call submit({call.args})")
        if est == u.prompt_tokens:
            print("ok    prompt estimate exact")
        else:
            print(
                f"WARN  prompt estimate {est} vs billed {u.prompt_tokens} "
                f"(overshoot={ledger.overshoot}); calibrate() absorbs it"
            )
        if budget and not u.thinking_tokens:
            print(
                "info  no separate reasoning: not a reasoning model, or no "
                "--reasoning-parser"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
