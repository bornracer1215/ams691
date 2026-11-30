# DeepSeek V4.1 Flash vs Qwen3.5-9B on ClassEval (pilot2 setup)

Same 6 tasks, caps, seed 0, thinking off, 2048-token replies; 84 matched runs per model.
Not yet run for Qwen, so left out: 12 runs (best_of_n @ 300k, single @ 300k).

Qwen: runs/pilot2, runs/c300k (Debate and Supervisor-Worker @ 300k) and runs/pilot2-300k (Single and Best-of-N @ 300k), on vLLM. DeepSeek: deepseek/deepseek-v4.1-flash via OpenRouter, pinned to DeepInfra fp8. Temperature is each provider's default.

## Mean score by topology and cap

| Cap | Topology | Qwen | DeepSeek | Δ | Qwen tokens | DeepSeek tokens | Qwen halted | DeepSeek halted |
|---|---|---|---|---|---|---|---|---|
| 30k | single | 0.62 | 0.94 | +0.32 | 14,036 | 7,504 | 1/6 | 0/6 |
| 30k | best_of_n | 0.63 | 0.96 | +0.33 | 11,756 | 12,669 | 6/6 | 6/6 |
| 30k | supervisor_worker | 0.68 | 0.96 | +0.28 | 20,201 | 18,234 | 6/6 | 6/6 |
| 30k | debate | 0.72 | 0.97 | +0.26 | 22,162 | 17,595 | 6/6 | 6/6 |
| 60k | single | 0.65 | 0.96 | +0.31 | 30,059 | 9,967 | 3/6 | 0/6 |
| 60k | best_of_n | 0.68 | 0.96 | +0.28 | 26,150 | 27,601 | 5/6 | 4/6 |
| 60k | supervisor_worker | 0.69 | 0.96 | +0.27 | 38,648 | 30,305 | 4/6 | 6/6 |
| 60k | debate | 0.66 | 0.96 | +0.30 | 26,904 | 32,369 | 6/6 | 6/6 |
| 120k | single | 0.51 | 0.92 | +0.42 | 13,344 | 6,811 | 0/6 | 0/6 |
| 120k | best_of_n | 0.66 | 0.97 | +0.31 | 39,567 | 27,537 | 3/6 | 0/6 |
| 120k | supervisor_worker | 0.53 | 0.96 | +0.43 | 65,449 | 40,393 | 4/6 | 1/6 |
| 120k | debate | 0.76 | 0.97 | +0.21 | 65,657 | 58,819 | 6/6 | 4/6 |
| 300k | single | – | – | | | | | |
| 300k | best_of_n | – | – | | | | | |
| 300k | supervisor_worker | 0.59 | 0.92 | +0.33 | 43,751 | 47,130 | 1/6 | 1/6 |
| 300k | debate | 0.72 | 0.96 | +0.24 | 92,436 | 60,651 | 2/6 | 0/6 |

## Mean score by task (all topologies; caps 30k, 60k, 120k)

| Task | Size | Qwen | DeepSeek | Qwen solved | DeepSeek solved |
|---|---|---|---|---|---|
| 0 | small | 0.00 | 0.89 | 0/12 | 3/12 |
| 4 | small | 0.30 | 0.92 | 0/12 | 2/12 |
| 15 | medium | 0.95 | 1.00 | 8/12 | 12/12 |
| 21 | large | 0.70 | 0.94 | 1/12 | 0/12 |
| 31 | medium | 0.94 | 1.00 | 7/12 | 12/12 |
| 46 | large | 1.00 | 1.00 | 12/12 | 11/12 |

## Overall (caps 30k, 60k, 120k)

- **Qwen3.5-9B**: mean score 0.649, fully solved 28/72, mean tokens 31,161, calls 7.7, completion share 18%, overshoot 0, context halts 0
- **DeepSeek V4.1 Flash**: mean score 0.957, fully solved 40/72, mean tokens 24,150, calls 5.5, completion share 21%, overshoot 110, context halts 0

## Caveats

- **Different models, one seed.** One run per topology x task x cap, as in pilot2. Differences between topologies within DeepSeek are within noise (no Holm-corrected p below 1.0 in analysis.md).
- **Ceiling.** DeepSeek scores 0.92-0.97 everywhere; 3 of the 6 tasks are saturated for it (15, 31, 46), so this subset barely separates topologies on DeepSeek. Harder tasks (or the 30-task b_classeval set) would.
- **300k for Qwen** comes from two runs: Debate and Supervisor-Worker from c300k (these 6 of its 30 tasks), Single and Best-of-N from pilot2-300k once it is run. Same model, server, seed and settings as pilot2. Qwen's context window is 32,768 tokens; DeepSeek's is ~1M. No run of either model has hit its window so far (context halts 0).
- **Token counts.** Qwen's prompt counts are exact (vLLM /tokenize). OpenRouter has no tokenizer endpoint, so DeepSeek's are calibrated estimates: over the 30k-120k runs' 398 calls they ran a median 158 tokens high (~3-5%), 42 calls were under by at most 550, and total ledger overshoot was 110 tokens in 3 runs (0 at 300k). No run exceeded its cap. Over-estimates make the forced final answer come slightly earlier than with exact counts.
- **Provider.** All DeepSeek calls went to DeepInfra (fp8), no fallback. Temperature is each provider's default for both models.
- **Cost.** About $0.19 on OpenRouter for the 72 runs at 30k-120k and about $0.25 for the 24 at 300k.
- An earlier run of this pilot had an estimate bug (54k overshoot, early forced answers) and was discarded; see commit "OpenRouter estimates: anchor on the same conversation only".

Reproduce the tables: `python runs/pilot-deepseek-classeval/compare_pilot2.py` from the repo root (rewrites this file without the caveats). It picks up runs/pilot2-300k when present.
