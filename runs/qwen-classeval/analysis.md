# Results

## classeval_pro

30 tasks; 1 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/0.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 30 | 1 | 0.725 [0.60, 0.83] |  |  | 11,528 | 17% | yes |
| 30,000 | best_of_n | 30 | 1 | 0.688 [0.56, 0.80] | -0.037 [-0.13, 0.05] | 0.935 | 12,554 | 100% | dominated |
| 30,000 | supervisor_worker | 30 | 1 | 0.583 [0.45, 0.71] | -0.142 [-0.28, -0.01] | 0.160 | 19,771 | 97% | dominated |
| 30,000 | debate | 30 | 1 | 0.678 [0.55, 0.80] | -0.046 [-0.17, 0.07] | 0.935 | 20,667 | 100% | dominated |
| 60,000 | single | 30 | 1 | 0.728 [0.61, 0.83] |  |  | 18,172 | 10% | dominated |
| 60,000 | best_of_n | 30 | 1 | 0.738 [0.62, 0.85] | +0.010 [-0.12, 0.13] | 1.000 | 30,661 | 90% | dominated |
| 60,000 | supervisor_worker | 30 | 1 | 0.729 [0.60, 0.85] | +0.000 [-0.12, 0.12] | 1.000 | 37,251 | 70% | dominated |
| 60,000 | debate | 30 | 1 | 0.685 [0.54, 0.81] | -0.043 [-0.15, 0.05] | 1.000 | 30,481 | 100% | dominated |
| 120,000 | single | 30 | 1 | 0.748 [0.64, 0.85] |  |  | 17,290 | 3% | dominated |
| 120,000 | best_of_n | 30 | 1 | 0.791 [0.68, 0.89] | +0.043 [-0.06, 0.15] | 0.969 | 42,252 | 47% | dominated |
| 120,000 | supervisor_worker | 30 | 1 | 0.681 [0.55, 0.81] | -0.067 [-0.19, 0.06] | 0.969 | 51,684 | 40% | dominated |
| 120,000 | debate | 30 | 1 | 0.754 [0.63, 0.86] | +0.005 [-0.11, 0.12] | 0.969 | 56,805 | 97% | dominated |
| 300,000 | single | 30 | 1 | 0.804 [0.71, 0.89] |  |  | 14,084 | 0% | yes |
| 300,000 | best_of_n | 30 | 1 | 0.747 [0.62, 0.86] | -0.057 [-0.16, 0.04] | 0.829 | 58,069 | 20% | dominated |
| 300,000 | supervisor_worker | 30 | 1 | 0.783 [0.69, 0.86] | -0.021 [-0.08, 0.04] | 0.829 | 104,651 | 27% | dominated |
| 300,000 | debate | 30 | 1 | 0.743 [0.62, 0.86] | -0.061 [-0.17, 0.04] | 0.829 | 102,160 | 37% | dominated |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.798 [0.58, 0.95] |  |  | 11,869 | 10% | dominated |
| 30,000 | best_of_n | 10 | 1 | 0.782 [0.58, 0.93] | -0.016 [-0.13, 0.09] | 0.750 | 14,208 | 100% | dominated |
| 30,000 | supervisor_worker | 10 | 1 | 0.657 [0.40, 0.88] | -0.140 [-0.37, 0.03] | 0.750 | 20,590 | 90% | dominated |
| 30,000 | debate | 10 | 1 | 0.688 [0.44, 0.89] | -0.109 [-0.32, 0.02] | 0.750 | 21,343 | 100% | dominated |
| 60,000 | single | 10 | 1 | 0.845 [0.74, 0.94] |  |  | 8,973 | 0% | yes |
| 60,000 | best_of_n | 10 | 1 | 0.828 [0.62, 0.97] | -0.017 [-0.26, 0.15] | 1.000 | 33,256 | 90% | dominated |
| 60,000 | supervisor_worker | 10 | 1 | 0.813 [0.60, 0.97] | -0.033 [-0.28, 0.15] | 1.000 | 41,017 | 90% | dominated |
| 60,000 | debate | 10 | 1 | 0.835 [0.64, 0.96] | -0.011 [-0.26, 0.16] | 1.000 | 33,598 | 100% | dominated |
| 120,000 | single | 10 | 1 | 0.743 [0.54, 0.90] |  |  | 9,400 | 0% | dominated |
| 120,000 | best_of_n | 10 | 1 | 0.823 [0.61, 0.97] | +0.079 [-0.15, 0.31] | 1.000 | 38,345 | 30% | dominated |
| 120,000 | supervisor_worker | 10 | 1 | 0.757 [0.54, 0.93] | +0.013 [-0.24, 0.29] | 1.000 | 49,849 | 40% | dominated |
| 120,000 | debate | 10 | 1 | 0.823 [0.62, 0.96] | +0.079 [-0.15, 0.32] | 1.000 | 53,736 | 100% | dominated |
| 300,000 | single | 10 | 1 | 0.859 [0.76, 0.94] |  |  | 9,548 | 0% | yes |
| 300,000 | best_of_n | 10 | 1 | 0.793 [0.59, 0.94] | -0.066 [-0.24, 0.09] | 1.000 | 43,988 | 10% | dominated |
| 300,000 | supervisor_worker | 10 | 1 | 0.856 [0.74, 0.95] | -0.003 [-0.10, 0.09] | 1.000 | 79,160 | 20% | dominated |
| 300,000 | debate | 10 | 1 | 0.837 [0.63, 0.98] | -0.021 [-0.20, 0.11] | 1.000 | 91,406 | 20% | dominated |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.887 [0.77, 0.97] |  |  | 14,687 | 40% | dominated |
| 30,000 | best_of_n | 10 | 1 | 0.813 [0.64, 0.95] | -0.074 [-0.30, 0.13] | 0.594 | 12,548 | 100% | dominated |
| 30,000 | supervisor_worker | 10 | 1 | 0.569 [0.31, 0.81] | -0.318 [-0.55, -0.11] | 0.094 | 18,860 | 100% | dominated |
| 30,000 | debate | 10 | 1 | 0.752 [0.51, 0.95] | -0.135 [-0.38, 0.09] | 0.594 | 20,819 | 100% | dominated |
| 60,000 | single | 10 | 1 | 0.783 [0.55, 0.98] |  |  | 22,956 | 20% | dominated |
| 60,000 | best_of_n | 10 | 1 | 0.686 [0.46, 0.89] | -0.097 [-0.36, 0.16] | 1.000 | 28,309 | 80% | dominated |
| 60,000 | supervisor_worker | 10 | 1 | 0.849 [0.71, 0.96] | +0.066 [-0.11, 0.28] | 1.000 | 35,112 | 60% | dominated |
| 60,000 | debate | 10 | 1 | 0.684 [0.44, 0.91] | -0.099 [-0.26, 0.00] | 0.750 | 29,888 | 100% | dominated |
| 120,000 | single | 10 | 1 | 0.898 [0.78, 0.98] |  |  | 16,122 | 0% | dominated |
| 120,000 | best_of_n | 10 | 1 | 0.909 [0.78, 0.99] | +0.010 [-0.04, 0.07] | 0.812 | 43,457 | 50% | yes |
| 120,000 | supervisor_worker | 10 | 1 | 0.719 [0.50, 0.90] | -0.179 [-0.35, -0.04] | 0.188 | 42,713 | 20% | dominated |
| 120,000 | debate | 10 | 1 | 0.720 [0.50, 0.92] | -0.179 [-0.37, -0.03] | 0.188 | 58,217 | 90% | dominated |
| 300,000 | single | 10 | 1 | 0.907 [0.80, 0.99] |  |  | 10,814 | 0% | yes |
| 300,000 | best_of_n | 10 | 1 | 0.839 [0.66, 0.98] | -0.067 [-0.24, 0.05] | 1.000 | 65,424 | 30% | dominated |
| 300,000 | supervisor_worker | 10 | 1 | 0.843 [0.70, 0.95] | -0.063 [-0.16, 0.01] | 0.750 | 111,511 | 20% | dominated |
| 300,000 | debate | 10 | 1 | 0.823 [0.64, 0.98] | -0.083 [-0.25, 0.02] | 1.000 | 97,273 | 30% | dominated |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.489 [0.29, 0.69] |  |  | 8,028 | 0% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.468 [0.26, 0.67] | -0.021 [-0.20, 0.10] | 1.000 | 10,906 | 100% | dominated |
| 30,000 | supervisor_worker | 10 | 1 | 0.521 [0.31, 0.71] | +0.032 [-0.22, 0.24] | 1.000 | 19,864 | 100% | dominated |
| 30,000 | debate | 10 | 1 | 0.595 [0.39, 0.80] | +0.105 [-0.03, 0.30] | 0.938 | 19,838 | 100% | yes |
| 60,000 | single | 10 | 1 | 0.557 [0.37, 0.74] |  |  | 22,588 | 10% | dominated |
| 60,000 | best_of_n | 10 | 1 | 0.700 [0.49, 0.88] | +0.143 [0.03, 0.28] | 0.188 | 30,418 | 100% | yes |
| 60,000 | supervisor_worker | 10 | 1 | 0.525 [0.27, 0.77] | -0.032 [-0.22, 0.15] | 1.000 | 35,626 | 60% | dominated |
| 60,000 | debate | 10 | 1 | 0.536 [0.29, 0.78] | -0.021 [-0.19, 0.14] | 1.000 | 27,958 | 100% | dominated |
| 120,000 | single | 10 | 1 | 0.603 [0.40, 0.79] |  |  | 26,347 | 10% | dominated |
| 120,000 | best_of_n | 10 | 1 | 0.642 [0.44, 0.83] | +0.039 [-0.16, 0.21] | 1.000 | 44,953 | 60% | dominated |
| 120,000 | supervisor_worker | 10 | 1 | 0.568 [0.30, 0.82] | -0.034 [-0.26, 0.16] | 1.000 | 62,489 | 60% | dominated |
| 120,000 | debate | 10 | 1 | 0.719 [0.50, 0.90] | +0.116 [0.00, 0.25] | 0.562 | 58,463 | 100% | yes |
| 300,000 | single | 10 | 1 | 0.647 [0.44, 0.83] |  |  | 21,890 | 0% | yes |
| 300,000 | best_of_n | 10 | 1 | 0.610 [0.36, 0.84] | -0.037 [-0.24, 0.13] | 1.000 | 64,795 | 20% | dominated |
| 300,000 | supervisor_worker | 10 | 1 | 0.650 [0.47, 0.81] | +0.003 [-0.12, 0.14] | 1.000 | 123,281 | 40% | dominated |
| 300,000 | debate | 10 | 1 | 0.570 [0.34, 0.79] | -0.077 [-0.31, 0.13] | 1.000 | 117,800 | 60% | dominated |


## Caveats

- Qwen3.5-9B via OpenRouter, pinned to DeepInfra bf16 **priority** (`deepinfra/bf16/priority`): the standard deepinfra/bf16 endpoint rate-limited most multi-agent runs (HTTP 429), so the batch was restarted from scratch on priority; every run here is on that endpoint. Context window 262k (vLLM runs had 32k; no run comes near either at these caps). Prompt counts are calibrated estimates (no tokenizer endpoint on OpenRouter); overshoot totals 340 tokens over 480 runs.
- Thinking off, seed 0, 2048-token replies, provider-default temperature, --max-steps 20 (as earlier ClassEval runs; no run hit it at any cap).
- Same 30 tasks as runs/b_classeval (--tasks 30). On the 6 pilot tasks, means differ from the vLLM pilot2 at 30k by up to 0.23 (Supervisor-Worker 0.68 vLLM vs 0.45 here): a different serving stack and sampling, one seed.
- "Halted" counts runs where any agent was forced to answer; at 30k nearly every multi-agent run has a sub-agent forced by its share of the budget.
- Supervisor-Worker's 6 zero scores: a merged class that fails every test (0, 26, 32, 46), a syntax error (76), and no answer (92).
- 60k: the batch hit the session's 30-minute limit for a background command at 109/120 and was resumed (finished runs skipped, the 11 interrupted ones re-run from scratch). No errors.
- Run-to-run noise: Single uses about a third of either cap (utilization 0.38 at 30k, 0.30 at 60k), so the cap barely constrains it, yet its per-task score moves by 0.155 on average between the two caps (7 tasks up, 7 down, one by a full 1.0). Differences of that size between topologies at one seed are noise.
- 300k: Single uses 5% of the cap on average, so a cap this large no longer constrains it. Multi-agent runs use 19–35%. 300k minus 120k per-task score changes, on average: Single 0.083 (8 up, 4 down), Best-of-N 0.119, Supervisor-Worker 0.173, Debate 0.150. Movement this large is the same run-to-run noise noted above.
- Fully solved vs mean score: at 300k Debate solves the most tasks (14/30) yet has the lowest mean (3 zeros). Supervisor-Worker solves only 6 but has 1 zero, so its classes mostly pass some tests and seldom pass all. Mean score and solve rate rank the topologies differently.
- Task 0 scores 0 for every topology at every cap (saturated). At 300k every run produced an answer, and the other zeros are classes that fail every test: Best-of-N 7, 76; Debate 22, 76; Supervisor-Worker none besides task 0.
