# Results

## classeval_pro

30 tasks; 9 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/139, classeval_pro/15, classeval_pro/31, classeval_pro/46, classeval_pro/58, classeval_pro/69, classeval_pro/72, classeval_pro/74, classeval_pro/80.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 30 | 1 | 0.911 [0.83, 0.97] |  |  | 9,750 | 13% | yes |
| 30,000 | best_of_n | 30 | 1 | 0.930 [0.85, 0.98] | +0.019 [-0.01, 0.06] | 1.000 | 12,734 | 100% | yes |
| 30,000 | supervisor_worker | 30 | 1 | 0.923 [0.84, 0.98] | +0.012 [-0.07, 0.11] | 1.000 | 17,232 | 100% | dominated |
| 30,000 | debate | 30 | 1 | 0.908 [0.83, 0.97] | -0.003 [-0.04, 0.03] | 1.000 | 18,803 | 100% | dominated |
| 60,000 | single | 30 | 1 | 0.888 [0.80, 0.96] |  |  | 7,917 | 0% | yes |
| 60,000 | best_of_n | 30 | 1 | 0.898 [0.82, 0.96] | +0.010 [-0.04, 0.06] | 1.000 | 26,741 | 50% | dominated |
| 60,000 | supervisor_worker | 30 | 1 | 0.831 [0.71, 0.93] | -0.057 [-0.17, 0.03] | 0.961 | 28,605 | 67% | dominated |
| 60,000 | debate | 30 | 1 | 0.904 [0.82, 0.96] | +0.015 [-0.03, 0.07] | 1.000 | 31,401 | 100% | dominated |
| 120,000 | single | 30 | 1 | 0.887 [0.78, 0.97] |  |  | 8,367 | 0% | dominated |
| 120,000 | best_of_n | 30 | 1 | 0.901 [0.82, 0.97] | +0.014 [-0.03, 0.07] | 1.000 | 32,210 | 13% | dominated |
| 120,000 | supervisor_worker | 30 | 1 | 0.871 [0.77, 0.95] | -0.016 [-0.10, 0.05] | 1.000 | 31,729 | 27% | dominated |
| 120,000 | debate | 30 | 1 | 0.912 [0.83, 0.97] | +0.025 [-0.02, 0.08] | 1.000 | 61,172 | 83% | dominated |
| 300,000 | single | 30 | 1 | 0.889 [0.81, 0.96] |  |  | 9,437 | 0% | yes |
| 300,000 | best_of_n | 30 | 1 | 0.910 [0.83, 0.97] | +0.021 [-0.01, 0.06] | 0.375 | 30,350 | 0% | dominated |
| 300,000 | supervisor_worker | 30 | 1 | 0.924 [0.84, 0.98] | +0.036 [0.01, 0.07] | 0.094 | 43,455 | 13% | dominated |
| 300,000 | debate | 30 | 1 | 0.920 [0.84, 0.98] | +0.032 [0.00, 0.07] | 0.125 | 84,455 | 7% | dominated |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.894 [0.69, 1.00] |  |  | 10,971 | 20% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.878 [0.68, 0.99] | -0.015 [-0.04, 0.00] | 1.000 | 14,512 | 100% | dominated |
| 30,000 | supervisor_worker | 10 | 1 | 0.989 [0.97, 1.00] | +0.096 [-0.02, 0.31] | 1.000 | 18,066 | 100% | yes |
| 30,000 | debate | 10 | 1 | 0.888 [0.69, 1.00] | -0.005 [-0.02, 0.00] | 1.000 | 19,961 | 100% | dominated |
| 60,000 | single | 10 | 1 | 0.888 [0.69, 1.00] |  |  | 9,270 | 0% | dominated |
| 60,000 | best_of_n | 10 | 1 | 0.888 [0.69, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 29,944 | 70% | dominated |
| 60,000 | supervisor_worker | 10 | 1 | 0.788 [0.49, 0.99] | -0.100 [-0.30, 0.00] | 1.000 | 35,980 | 90% | dominated |
| 60,000 | debate | 10 | 1 | 0.888 [0.69, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 34,494 | 100% | dominated |
| 120,000 | single | 10 | 1 | 0.888 [0.69, 1.00] |  |  | 8,780 | 0% | yes |
| 120,000 | best_of_n | 10 | 1 | 0.888 [0.69, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 33,324 | 10% | dominated |
| 120,000 | supervisor_worker | 10 | 1 | 0.895 [0.69, 1.00] | +0.006 [0.00, 0.02] | 1.000 | 35,310 | 40% | dominated |
| 120,000 | debate | 10 | 1 | 0.883 [0.68, 1.00] | -0.005 [-0.02, 0.00] | 1.000 | 63,426 | 100% | dominated |
| 300,000 | single | 10 | 1 | 0.888 [0.69, 1.00] |  |  | 9,118 | 0% | dominated |
| 300,000 | best_of_n | 10 | 1 | 0.888 [0.69, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 34,147 | 0% | dominated |
| 300,000 | supervisor_worker | 10 | 1 | 0.895 [0.69, 1.00] | +0.006 [0.00, 0.02] | 1.000 | 61,014 | 20% | dominated |
| 300,000 | debate | 10 | 1 | 0.888 [0.69, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 86,537 | 10% | dominated |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.945 [0.85, 1.00] |  |  | 8,718 | 10% | dominated |
| 30,000 | best_of_n | 10 | 1 | 0.992 [0.98, 1.00] | +0.048 [-0.02, 0.15] | 1.000 | 12,487 | 100% | yes |
| 30,000 | supervisor_worker | 10 | 1 | 0.936 [0.85, 1.00] | -0.008 [-0.10, 0.06] | 1.000 | 16,776 | 100% | dominated |
| 30,000 | debate | 10 | 1 | 0.950 [0.88, 1.00] | +0.005 [-0.06, 0.06] | 1.000 | 18,613 | 100% | dominated |
| 60,000 | single | 10 | 1 | 0.955 [0.86, 1.00] |  |  | 6,642 | 0% | yes |
| 60,000 | best_of_n | 10 | 1 | 0.887 [0.78, 0.98] | -0.067 [-0.15, 0.00] | 0.750 | 25,727 | 40% | dominated |
| 60,000 | supervisor_worker | 10 | 1 | 0.818 [0.60, 1.00] | -0.136 [-0.34, 0.00] | 1.000 | 25,838 | 50% | dominated |
| 60,000 | debate | 10 | 1 | 0.936 [0.87, 1.00] | -0.018 [-0.08, 0.04] | 1.000 | 29,774 | 100% | dominated |
| 120,000 | single | 10 | 1 | 0.904 [0.80, 1.00] |  |  | 7,910 | 0% | dominated |
| 120,000 | best_of_n | 10 | 1 | 0.913 [0.82, 1.00] | +0.009 [-0.06, 0.07] | 1.000 | 30,304 | 10% | dominated |
| 120,000 | supervisor_worker | 10 | 1 | 0.930 [0.85, 1.00] | +0.026 [-0.01, 0.08] | 1.000 | 34,208 | 20% | dominated |
| 120,000 | debate | 10 | 1 | 0.956 [0.88, 1.00] | +0.052 [-0.02, 0.14] | 1.000 | 58,393 | 80% | dominated |
| 300,000 | single | 10 | 1 | 0.892 [0.78, 1.00] |  |  | 11,374 | 0% | dominated |
| 300,000 | best_of_n | 10 | 1 | 0.956 [0.88, 1.00] | +0.064 [-0.02, 0.17] | 1.000 | 28,020 | 0% | dominated |
| 300,000 | supervisor_worker | 10 | 1 | 0.964 [0.89, 1.00] | +0.072 [0.00, 0.18] | 1.000 | 34,510 | 10% | dominated |
| 300,000 | debate | 10 | 1 | 0.973 [0.92, 1.00] | +0.081 [0.00, 0.17] | 0.750 | 68,795 | 0% | dominated |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 10 | 1 | 0.895 [0.81, 0.96] |  |  | 9,560 | 10% | yes |
| 30,000 | best_of_n | 10 | 1 | 0.919 [0.84, 0.98] | +0.025 [-0.03, 0.09] | 1.000 | 11,204 | 100% | yes |
| 30,000 | supervisor_worker | 10 | 1 | 0.844 [0.62, 0.99] | -0.051 [-0.23, 0.06] | 1.000 | 16,855 | 100% | dominated |
| 30,000 | debate | 10 | 1 | 0.887 [0.80, 0.96] | -0.008 [-0.08, 0.06] | 1.000 | 17,834 | 100% | dominated |
| 60,000 | single | 10 | 1 | 0.822 [0.68, 0.94] |  |  | 7,839 | 0% | dominated |
| 60,000 | best_of_n | 10 | 1 | 0.919 [0.82, 0.98] | +0.097 [0.01, 0.19] | 0.234 | 24,551 | 40% | dominated |
| 60,000 | supervisor_worker | 10 | 1 | 0.886 [0.79, 0.96] | +0.064 [-0.03, 0.18] | 0.844 | 23,996 | 60% | dominated |
| 60,000 | debate | 10 | 1 | 0.886 [0.80, 0.97] | +0.065 [-0.07, 0.20] | 0.844 | 29,934 | 100% | dominated |
| 120,000 | single | 10 | 1 | 0.868 [0.66, 0.99] |  |  | 8,412 | 0% | dominated |
| 120,000 | best_of_n | 10 | 1 | 0.902 [0.80, 0.98] | +0.034 [-0.07, 0.17] | 1.000 | 33,003 | 20% | dominated |
| 120,000 | supervisor_worker | 10 | 1 | 0.787 [0.59, 0.94] | -0.081 [-0.31, 0.11] | 1.000 | 25,670 | 20% | dominated |
| 120,000 | debate | 10 | 1 | 0.896 [0.80, 0.98] | +0.028 [-0.08, 0.17] | 1.000 | 61,697 | 70% | dominated |
| 300,000 | single | 10 | 1 | 0.886 [0.79, 0.95] |  |  | 7,820 | 0% | yes |
| 300,000 | best_of_n | 10 | 1 | 0.885 [0.78, 0.97] | -0.001 [-0.05, 0.04] | 1.000 | 28,882 | 0% | dominated |
| 300,000 | supervisor_worker | 10 | 1 | 0.915 [0.83, 0.98] | +0.029 [0.00, 0.06] | 0.750 | 34,840 | 10% | dominated |
| 300,000 | debate | 10 | 1 | 0.900 [0.80, 0.97] | +0.014 [-0.02, 0.05] | 1.000 | 98,032 | 10% | dominated |


## Caveats

- DeepSeek V4.1 Flash via OpenRouter, pinned to DeepInfra fp8 (`deepinfra/fp8`); no rate-limit errors and no failed runs at any cap. Prompt counts are calibrated estimates (no tokenizer endpoint on OpenRouter); overshoot totals 131 tokens over 480 runs.
- Thinking off, seed 0, 2048-token replies, provider-default temperature, --max-steps 20. Two Supervisor-Worker runs at 300k hit the step limit; no other run did. Same 30 tasks as runs/qwen-classeval (--tasks 30).
- 30k: the container restarted at 68/120 and the batch was resumed (finished runs skipped, interrupted ones re-run from scratch). 60k, 120k and 300k ran as one batch; its log (runs/deepseek-classeval-60k-300k.log) stops at run 31/360 because a pre-commit hook rewrote the file while the batch was writing to it. All 360 runs finished with status ok; results.csv and the traces are complete.
- Near ceiling: Single scores 0.89-0.91 at every cap and fully solves 17-20 of 30; 9 of 30 tasks are saturated across all caps (13 at 30k alone). There is little room left for a topology to beat Single on this task set.
- Single uses 3-13% of the cap from 60k up (about 8-9k tokens whatever the cap), so caps above 60k do not constrain it.
- 300k: all three multi-agent topologies are above Single (+0.02 to +0.04) and Supervisor-Worker's CI excludes zero and Debate's touches it, but none survives Holm (p 0.09-0.38). Single's 0.889 at 300k is its lowest across caps (it fully solves 17, vs 20 at 30k and 120k), and Single's per-task score moves 0.055 on average between 120k and 300k, so part of that gap is Single's own noise.
- Zeros: task 76 scores 0 for nearly every topology at every cap (classes that fail every test). Supervisor-Worker gave no answer on task 7 at 30k and on tasks 36 and 93 at 60k.
