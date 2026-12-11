# Does Orchestration Pay?

A token-matched ablation of multi-agent LLM topologies.
AMS 691.01, Ideas in AI/ML, Fall 2026. Parth Kambli, Viraj Chogle, Hritwik Biyani.

Under one hard token budget shared by every agent in a run, does multi-agent
structure help, and on which tasks? This repository holds the metering
harness, two benchmark ports, four topologies on one shared agent loop, every
run we report, and the analysis that produced the figures in the report.

---

## 1. Repository and frozen version

- **Repository:** `https://github.com/bornracer1215/ams691`
- **Frozen version for the report:** commit `16027f9` on `main`

Every number in the report was produced at commit `16027f9`. That commit holds
the code, the raw `results.csv` files and the per-run JSONL traces under
`runs/`. Later commits on `main` change documentation only, so `main` is the
right place to read and `16027f9` is the right place to verify results.

```bash
git clone https://github.com/bornracer1215/ams691.git
cd ams691
git checkout 16027f9     # the exact state the report's numbers came from
```

The branches `mort`, `vllm-client` and `pilot2-300k` are historical.
`pilot2-300k` holds one pilot run set that the 30-task grid superseded. It is
not used in the report.

### What is finished and what is not

| Component | Status |
|---|---|
| Token-metering harness (D1) | Complete, tested |
| Four topologies on one loop (D2) | Complete, tested |
| ClassEval-Pro grid: 2 models x 4 topologies x 4 caps x 30 tasks (D3) | Complete, 960 runs |
| Analysis: CIs, permutation tests, frontier, power (D4) | Complete |
| LiveSQLBench port, grader, agent tools | Complete |
| LiveSQLBench experiments | **Partial.** 12 vetted tasks, DeepSeek at two caps. Qwen coverage is 6 tasks |
| Multiple seeds per configuration | **Not done.** One seed throughout. See report section 8 |
| Self-written task suite | **Cut.** Dropped to stay in budget |

---

## 2. Architecture and execution path

### Layers

```
src/dop/
  clients/        model providers; know nothing about budgets
    base.py       LLMClient protocol, Message, Response, Usage
    vllm.py       self-hosted vLLM; exact prompt counts via /tokenize
    openrouter.py hosted models; calibrated estimates, pinned providers
    gemini.py     Google AI Studio
    mock.py       deterministic fake provider; every test uses this
  meter/          token accounting, layered on clients/
    ledger.py     BudgetLedger, Reservation, BudgetExhausted
    client.py     MeteredClient, the only sanctioned path to a model
    trace.py      TraceWriter; one JSONL record stream per run
  sandbox.py      untrusted code in a fresh podman/docker container
  agent.py        the single ReAct loop every agent in every topology runs
  topologies/     single, best_of_n, supervisor_worker, debate
  runner.py       run_one: one topology x task x cap, graded and traced
  tasks/          classeval_pro, livesqlbench; pinned, hash-checked
  batch.py        resumable batch runner over the job grid
  analysis.py     CIs, paired permutation tests, frontier, power projection
```

### Execution path of a single run

1. **`batch.py`** enumerates the grid of benchmark, tasks, topologies, caps and
   seeds. It orders jobs so topologies stay paired on the same task, then
   dispatches each to `runner.run_one`.
2. **`runner.run_one`** builds a `BudgetLedger(cap)`, a `TraceWriter` and a
   `MeteredClient` bound to both. It then calls `topology.run(task, client)`.
   Everything a fair comparison must hold equal lives here and in `RunConfig`,
   never in a topology. That covers the cap, the seed, temperature, the
   thinking budget, `max_output_tokens` and grading.
3. **The topology** gets sub-agents via `client.for_agent()` and budget slices
   via `client.ledger.allocate()`. It builds no ledger, trace or grader of its
   own, and it never sees the grader.
4. **`agent.react()`** runs every agent. It estimates the prompt, reserves
   `prompt + max_output + thinking`, calls, commits the provider's real usage,
   dispatches the tool call, and repeats. When the remaining budget or the
   model's context window no longer covers another step plus a final call, the
   agent is forced to answer immediately and may only call `submit`.
5. **`sandbox.py`** runs any generated code in a fresh container. There is no
   network, the root filesystem is read-only, the host environment is not
   visible, and no state is shared between calls.
6. **The benchmark grades** the final answer. Multi-candidate topologies also
   have every candidate graded, as an oracle pass@N diagnostic. That score
   never feeds back into selection.
7. **`trace.finish()`** writes the ledger summary, the score and the topology
   detail. The output is one `<run_id>.jsonl` per run, plus one row in
   `results.csv`.

### The accounting invariant

Every model call goes through `MeteredClient`. Nothing else may reach a
provider SDK.

The ledger charges prompt tokens, which re-include the whole conversation
every turn. It charges completion tokens and hidden reasoning tokens. It
charges tool output, as prompt tokens on the following call, and messages
between agents the same way.

Reservation happens before the call, because completion length is unknown in
advance. Charging after the fact would overshoot the cap.

Measured result over the 960 reported runs: no run exceeded its cap. Overshoot
was 340 tokens of 18.84M on Qwen, or 0.0018%, and 131 of 13.63M on DeepSeek, or
0.0010%.

---

## 3. Environment and dependencies

- **Python 3.14**, set in `.python-version`
- **[uv](https://docs.astral.sh/uv/)** for dependency management
- **podman**, or Docker, for grading and code execution

Declared dependencies in `pyproject.toml`: `google-genai>=1.0`,
`llm-sandbox[podman]>=0.3.46`, `pytest>=8`, `python-dotenv>=1.2.4`,
`pre-commit>=4.7.0` and `certifi`. `analysis.py` uses the standard library
only.

```bash
uv sync
uv run pytest -q                      # ~70 tests, no API key needed
uv run python examples/smoke_run.py   # simulated fan-out, no API calls
uv run pre-commit install             # ruff lint and format on commit
```

Sandbox setup:

```bash
# Linux
systemctl --user enable --now podman.socket
# macOS or Windows
podman machine init && podman machine start
# or Docker: Docker Desktop, or `colima start` on macOS
export DOP_SANDBOX_BACKEND=podman   # or docker
```

The sandbox image builds itself on first use. Tests that need a sandbox are
skipped if neither backend is present.

Credentials go in `.env` at the repo root, which is gitignored, or in the
environment:

```bash
OPENROUTER_API_KEY=...                # the reported runs
OPENROUTER_MODEL=qwen/qwen3.5-9b
OPENROUTER_PROVIDER=deepinfra/bf16    # pins the endpoint
GEMINI_API_KEY=...                    # optional, pilots only
VLLM_BASE_URL=http://host:8000        # optional, self-hosted pilots
```

The benchmarks pin themselves by commit or revision hash, with a per-file
sha256. They download on first use into `~/.cache/dop`, which `DOP_CACHE_DIR`
overrides.

---

## 4. Reproduction procedure

Every table in the report comes from one of the commands below. The committed
`results.csv` and `analysis.md` in each run directory are the exact outputs,
so you can verify the report without re-running anything.

### The main grid (report sections 7.2 to 7.7)

```bash
# Qwen3.5-9B. The endpoint is pinned by OPENROUTER_PROVIDER.
OPENROUTER_PROVIDER=deepinfra/bf16 \
uv run python -m dop.batch --benchmark classeval_pro --tasks 30 \
    --caps 30000,60000,120000,300000 --seeds 0 --workers 8 \
    --provider openrouter --model qwen/qwen3.5-9b \
    --out runs/qwen-classeval

# DeepSeek V4.1 Flash
OPENROUTER_PROVIDER=deepinfra/fp8 \
uv run python -m dop.batch --benchmark classeval_pro --tasks 30 \
    --caps 30000,60000,120000,300000 --seeds 0 --workers 8 \
    --provider openrouter --model deepseek/deepseek-v4.1-flash \
    --out runs/deepseek-classeval
```

`--provider` selects the client, which is `vllm`, `gemini` or `openrouter`.
The OpenRouter endpoint is pinned by the `OPENROUTER_PROVIDER` environment
variable. That is what keeps every call in a run on one quantization.

Each command is 480 runs. `batch.py` is resumable. Re-run the same command and
finished runs are skipped, while failed or interrupted ones re-run.
`--dry-run` lists the grid. `--summarize` rebuilds `results.csv` from existing
traces.

### Per-model analysis (report sections 7.2, 7.5, 7.7)

```bash
uv run python -m dop.analysis runs/qwen-classeval --frontier frontier.csv \
    > runs/qwen-classeval/analysis.md
uv run python -m dop.analysis runs/deepseek-classeval --frontier frontier.csv \
    > runs/deepseek-classeval/analysis.md
uv run python -m dop.analysis runs/qwen-classeval --power   # section 8
```

### Cross-model comparison (report sections 7.3, 7.4, 7.6)

```bash
uv run python examples/compare_models.py \
    runs/qwen-classeval runs/deepseek-classeval \
    > runs/qwen-vs-deepseek-classeval.md
```

### LiveSQLBench (report section 7.8)

```bash
OPENROUTER_PROVIDER=deepinfra/fp8 \
uv run python -m dop.batch --benchmark livesqlbench --max-steps 100 \
    --task-ids gaming_4,cybermarket_4,museum_6,disaster_1,cybermarket_5,\
disaster_2,cross_db_1,robot_4,cross_db_8,museum_1,gaming_8,insider_4 \
    --caps 120000,300000 --seeds 0 \
    --provider openrouter --model deepseek/deepseek-v4.1-flash \
    --out runs/pilot-deepseek-livesql
```

The vetting protocol, and the three tasks whose gold answer is wrong, are
documented in `runs/livesql-vetting.md`.

### Where each report table comes from

| Report section | Source |
|---|---|
| 7.1 cap held, overshoot | `runs/{qwen,deepseek}-classeval/results.csv` |
| 7.2 score by cap | `runs/qwen-vs-deepseek-classeval.md` |
| 7.3 model gap, significance | same file |
| 7.4 difficulty strata | `results.csv`, stratified by Single's per-task mean |
| 7.5 cap versus score | `results.csv`, Single rows |
| 7.6 tokens per solve | `results.csv`, `solved` and `spent` columns |
| 7.8 LiveSQL | `runs/pilot-deepseek-livesql/analysis.md` |
| 7.9 pilot reversal | `runs/pilot2/analysis.md`, against the grid |

---

## 5. Verification and ownership

### Verification

The accounting claim is testable without an API key:

```bash
uv run pytest -q tests/test_cap_enforcement.py
```

That is ten tests. A runaway agent halts at the cap and never exceeds it. The
ledger total equals the sum of provider-reported usage exactly. Parallel agents
sharing one cap never collectively overspend. Allocation never starves a
worker. Thinking tokens are charged. Failed calls release their hold. Context
re-growth is charged every turn. A tokenizer undercount surfaces as recorded
overshoot, rather than as a silent breach.

The other suites cover the rest. `test_topologies.py` checks each topology's
contract, including that the supervisor must delegate before it may submit.
`test_agent.py` checks the forced final answer at the budget, the step limit
and the context window. `test_sandbox.py` checks that there is no network, a
read-only root, no host environment and no shared state. `test_analysis.py`
checks Holm against a hand computation, and the sign-flip test against exact
enumeration. `test_batch.py` checks resume, re-run of failures, and pairing.
`test_classeval_pro.py` and `test_livesqlbench.py` check the subset rules, the
graders, and that reference solutions score 1.0.

Raw evidence for every number in the report is committed. There is one JSONL
trace per run under `runs/<set>/`, plus `results.csv` and `analysis.md` per
set.

### Ownership

We divided the work into five packages. Each has one primary owner. All three
of us reviewed every protocol decision.

| Package | Owner | Deliverable |
|---|---|---|
| WP1, harness and ledger design | Parth Kambli | Reserve-then-commit scheme, allocation rule for parallel agents, cap-enforcement test design, experimental protocol |
| WP2, benchmarks and task selection | Parth Kambli and Hritwik Biyani | ClassEval-Pro and LiveSQLBench loaders, subsets, graders, agent tool interfaces |
| WP3, clients and run infrastructure | Viraj Chogle | vLLM client with exact token counts, resumable batch runner, podman sandbox |
| WP4, analysis | Viraj Chogle | Bootstrap CIs, sign-flip permutation tests, Holm correction, frontier, power projection |
| WP5, two-model grid and vetting | Hritwik Biyani | OpenRouter client with calibrated estimates and provider pinning, the 960-run grid, LiveSQL task vetting, comparison script |

The report and the presentation were written by all three, led by Parth
Kambli.

Commit history does not map cleanly onto ownership. Much of the implementation
was written with Claude Code, under each owner's direction. The table above
reflects who designed, directed and reviewed each package.

### AI tool disclosure

This follows the course policy.

**Tool:** Claude, through Claude Code.

**How:** prototyping the topologies and clients, writing tests, drafting
analysis code, running and summarizing batches, and drafting and editing the
report and this README.

**Stage:** throughout, from design through write-up. A substantial share of the
commits in this repository are machine-authored, under direction and review.

We constrained it deliberately in four places. We narrowed scope to stay within
deadlines. We kept paid API runs small. We chose the equal-spend reading over
score-per-token when the two disagreed. And we traced every headline gain back
to single runs before relying on it.

All experimental design decisions, the interpretation of results, and the
claims made in the report are the authors'.
