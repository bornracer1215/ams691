# Results

## classeval_pro

30 tasks; 13 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/108, classeval_pro/139, classeval_pro/15, classeval_pro/17, classeval_pro/31, classeval_pro/46, classeval_pro/58, classeval_pro/69, classeval_pro/72, classeval_pro/74, classeval_pro/80, classeval_pro/92, classeval_pro/93.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 30 | 1 | 0.911 [0.83, 0.97] |  |  | 9,750 | 13% | yes |
| 30,000 | best_of_n | 30 | 1 | 0.930 [0.85, 0.98] | +0.019 [-0.01, 0.06] | 1.000 | 12,734 | 100% | yes |
| 30,000 | supervisor_worker | 30 | 1 | 0.923 [0.84, 0.98] | +0.012 [-0.07, 0.11] | 1.000 | 17,232 | 100% | dominated |
| 30,000 | debate | 30 | 1 | 0.908 [0.83, 0.97] | -0.003 [-0.04, 0.03] | 1.000 | 18,803 | 100% | dominated |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.894 [0.69, 1.00] |  |  | 10,971 | 20% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.878 [0.68, 0.99] | -0.015 [-0.04, 0.00] | 1.000 | 14,512 | 100% | dominated |
| 30,000 | supervisor_worker | 10 | 1 | 0.989 [0.97, 1.00] | +0.096 [-0.02, 0.31] | 1.000 | 18,066 | 100% | yes |
| 30,000 | debate | 10 | 1 | 0.888 [0.69, 1.00] | -0.005 [-0.02, 0.00] | 1.000 | 19,961 | 100% | dominated |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.945 [0.85, 1.00] |  |  | 8,718 | 10% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.992 [0.98, 1.00] | +0.048 [-0.02, 0.15] | 1.000 | 12,487 | 100% | yes |
| 30,000 | supervisor_worker | 10 | 1 | 0.936 [0.85, 1.00] | -0.008 [-0.10, 0.06] | 1.000 | 16,776 | 100% | dominated |
| 30,000 | debate | 10 | 1 | 0.950 [0.88, 1.00] | +0.005 [-0.06, 0.06] | 1.000 | 18,613 | 100% | dominated |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.895 [0.81, 0.96] |  |  | 9,560 | 10% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.919 [0.84, 0.98] | +0.025 [-0.03, 0.09] | 1.000 | 11,204 | 100% | yes |
| 30,000 | supervisor_worker | 10 | 1 | 0.844 [0.62, 0.99] | -0.051 [-0.23, 0.06] | 1.000 | 16,855 | 100% | dominated |
| 30,000 | debate | 10 | 1 | 0.887 [0.80, 0.96] | -0.008 [-0.08, 0.06] | 1.000 | 17,834 | 100% | dominated |


## Caveats

- DeepSeek V4.1 Flash via OpenRouter, pinned to DeepInfra fp8 (`deepinfra/fp8`); no rate-limit errors. Prompt counts are calibrated estimates (no tokenizer endpoint on OpenRouter); overshoot totals 34 tokens over 120 runs at 30k.
- Thinking off, seed 0, 2048-token replies, provider-default temperature, --max-steps 20 (no run hit it at 30k). Same 30 tasks as runs/qwen-classeval (--tasks 30).
- 30k: the container restarted at 68/120 and the batch was resumed (finished runs skipped, interrupted ones re-run from scratch). No errors.
- Near ceiling: Single scores 0.911 and fully solves 20/30; 13 of 30 tasks are saturated (every topology >= 0.95 or <= 0.05). Qwen at 30k scored 0.725 with 1 saturated task. There is little room left for a topology to beat Single on this task set.
- Zeros: task 76 scores 0 for Single, Best-of-N and Debate (classes that fail every test); Supervisor-Worker's only zero is task 7, where it gave no answer.
