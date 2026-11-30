# Results

## classeval_pro

30 tasks; 4 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/0, classeval_pro/46, classeval_pro/76, classeval_pro/92.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 30 | 1 | 0.672 [0.54, 0.80] |  |  | 20,240 | 3% | yes |
| 120,000 | best_of_n | 30 | 1 | 0.761 [0.65, 0.86] | +0.090 [-0.00, 0.20] | 0.289 | 45,145 | 43% | yes |
| 120,000 | supervisor_worker | 30 | 1 | 0.689 [0.58, 0.80] | +0.018 [-0.10, 0.14] | 1.000 | 66,514 | 53% | dominated |
| 120,000 | debate | 30 | 1 | 0.698 [0.56, 0.83] | +0.027 [-0.11, 0.15] | 1.000 | 65,667 | 93% | dominated |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 10 | 1 | 0.600 [0.33, 0.85] |  |  | 21,595 | 0% | yes |
| 120,000 | best_of_n | 10 | 1 | 0.828 [0.63, 0.97] | +0.228 [0.02, 0.47] | 0.188 | 41,655 | 40% | yes |
| 120,000 | supervisor_worker | 10 | 1 | 0.615 [0.38, 0.84] | +0.015 [-0.24, 0.29] | 0.906 | 66,433 | 30% | dominated |
| 120,000 | debate | 10 | 1 | 0.793 [0.59, 0.96] | +0.193 [0.02, 0.42] | 0.188 | 63,369 | 90% | dominated |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 10 | 1 | 0.768 [0.54, 0.95] |  |  | 19,520 | 0% | yes |
| 120,000 | best_of_n | 10 | 1 | 0.848 [0.69, 0.98] | +0.080 [-0.05, 0.22] | 1.000 | 41,404 | 40% | yes |
| 120,000 | supervisor_worker | 10 | 1 | 0.866 [0.77, 0.95] | +0.098 [-0.07, 0.30] | 1.000 | 60,937 | 70% | yes |
| 120,000 | debate | 10 | 1 | 0.672 [0.40, 0.91] | -0.096 [-0.34, 0.08] | 1.000 | 64,535 | 90% | dominated |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 10 | 1 | 0.647 [0.44, 0.83] |  |  | 19,604 | 10% | yes |
| 120,000 | best_of_n | 10 | 1 | 0.608 [0.42, 0.78] | -0.038 [-0.12, 0.06] | 1.000 | 52,377 | 50% | dominated |
| 120,000 | supervisor_worker | 10 | 1 | 0.586 [0.40, 0.76] | -0.060 [-0.18, 0.06] | 1.000 | 72,171 | 60% | dominated |
| 120,000 | debate | 10 | 1 | 0.630 [0.39, 0.84] | -0.017 [-0.25, 0.20] | 1.000 | 69,098 | 100% | dominated |

## Projection: tasks needed to detect a difference (not a result)

From the spread (SD) of each topology's per-task score difference to Single in these runs; n = ((1.96 + 0.84) x SD / delta)^2.

| Benchmark | Cap | Topology | Tasks observed | SD of difference | n for delta 0.10 | n for delta 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| classeval_pro | 120,000 | best_of_n | 30 | 0.285 | 64 | 256 |
| classeval_pro | 120,000 | supervisor_worker | 30 | 0.339 | 91 | 361 |
| classeval_pro | 120,000 | debate | 30 | 0.375 | 111 | 442 |

