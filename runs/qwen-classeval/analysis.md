# Results

## classeval_pro

30 tasks; 4 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/0, classeval_pro/17, classeval_pro/76, classeval_pro/80.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 30 | 1 | 0.725 [0.60, 0.83] |  |  | 11,528 | 17% | yes |
| 30,000 | best_of_n | 30 | 1 | 0.688 [0.56, 0.80] | -0.037 [-0.13, 0.05] | 0.935 | 12,554 | 100% | dominated |
| 30,000 | supervisor_worker | 30 | 1 | 0.583 [0.45, 0.71] | -0.142 [-0.28, -0.01] | 0.160 | 19,771 | 97% | dominated |
| 30,000 | debate | 30 | 1 | 0.678 [0.55, 0.80] | -0.046 [-0.17, 0.07] | 0.935 | 20,667 | 100% | dominated |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.798 [0.58, 0.95] |  |  | 11,869 | 10% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.782 [0.58, 0.93] | -0.016 [-0.13, 0.09] | 0.750 | 14,208 | 100% | dominated |
| 30,000 | supervisor_worker | 10 | 1 | 0.657 [0.40, 0.88] | -0.140 [-0.37, 0.03] | 0.750 | 20,590 | 90% | dominated |
| 30,000 | debate | 10 | 1 | 0.688 [0.44, 0.89] | -0.109 [-0.32, 0.02] | 0.750 | 21,343 | 100% | dominated |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.887 [0.77, 0.97] |  |  | 14,687 | 40% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.813 [0.64, 0.95] | -0.074 [-0.30, 0.13] | 0.594 | 12,548 | 100% | yes |
| 30,000 | supervisor_worker | 10 | 1 | 0.569 [0.31, 0.81] | -0.318 [-0.55, -0.11] | 0.094 | 18,860 | 100% | dominated |
| 30,000 | debate | 10 | 1 | 0.752 [0.51, 0.95] | -0.135 [-0.38, 0.09] | 0.594 | 20,819 | 100% | dominated |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.489 [0.29, 0.69] |  |  | 8,028 | 0% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.468 [0.26, 0.67] | -0.021 [-0.20, 0.10] | 1.000 | 10,906 | 100% | dominated |
| 30,000 | supervisor_worker | 10 | 1 | 0.521 [0.31, 0.71] | +0.032 [-0.22, 0.24] | 1.000 | 19,864 | 100% | dominated |
| 30,000 | debate | 10 | 1 | 0.595 [0.39, 0.80] | +0.105 [-0.03, 0.30] | 0.938 | 19,838 | 100% | yes |


## Caveats

- Qwen3.5-9B via OpenRouter, pinned to DeepInfra bf16 **priority** (`deepinfra/bf16/priority`): the standard deepinfra/bf16 endpoint rate-limited most multi-agent runs (HTTP 429), so the batch was restarted from scratch on priority; every run here is on that endpoint. Context window 262k (vLLM runs had 32k; no run comes near either at these caps). Prompt counts are calibrated estimates (no tokenizer endpoint on OpenRouter); overshoot totals 167 tokens over 120 runs.
- Thinking off, seed 0, 2048-token replies, provider-default temperature, --max-steps 20 (as earlier ClassEval runs; no run hit it).
- Same 30 tasks as runs/b_classeval (--tasks 30). On the 6 pilot tasks, means differ from the vLLM pilot2 at 30k by up to 0.23 (Supervisor-Worker 0.68 vLLM vs 0.45 here): a different serving stack and sampling, one seed.
- "Halted" counts runs where any agent was forced to answer; at 30k nearly every multi-agent run has a sub-agent forced by its share of the budget.
- Supervisor-Worker's 6 zero scores: a merged class that fails every test (0, 26, 32, 46), a syntax error (76), and no answer (92).
