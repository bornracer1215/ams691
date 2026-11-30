# Results

## classeval_pro

6 tasks; 1 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/0.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 6 | 1 | 0.669 [0.34, 0.97] |  |  | 11,594 | 33% | yes |
| 30,000 | best_of_n | 6 | 1 | 0.643 [0.33, 0.93] | -0.026 [-0.15, 0.06] | 1.000 | 12,308 | 100% | dominated |
| 30,000 | supervisor_worker | 6 | 1 | 0.717 [0.38, 1.00] | +0.048 [0.00, 0.11] | 1.000 | 12,320 | 33% | yes |
| 30,000 | debate | 6 | 1 | 0.671 [0.33, 0.97] | +0.002 [-0.02, 0.03] | 1.000 | 15,816 | 100% | dominated |
| 60,000 | single | 6 | 1 | 0.679 [0.35, 0.98] |  |  | 15,245 | 17% | dominated |
| 60,000 | best_of_n | 6 | 1 | 0.696 [0.36, 0.98] | +0.017 [0.00, 0.05] | 1.000 | 24,038 | 100% | dominated |
| 60,000 | supervisor_worker | 6 | 1 | 0.390 [0.12, 0.67] | -0.289 [-0.59, -0.03] | 0.375 | 34,418 | 67% | dominated |
| 60,000 | debate | 6 | 1 | 0.690 [0.36, 0.99] | +0.010 [0.00, 0.03] | 1.000 | 28,350 | 100% | dominated |
| 120,000 | single | 6 | 1 | 0.678 [0.34, 0.98] |  |  | 14,442 | 0% | dominated |
| 120,000 | best_of_n | 6 | 1 | 0.611 [0.30, 0.87] | -0.067 [-0.17, 0.03] | 0.750 | 33,055 | 33% | dominated |
| 120,000 | supervisor_worker | 6 | 1 | 0.587 [0.30, 0.83] | -0.090 [-0.19, 0.01] | 0.750 | 64,126 | 50% | dominated |
| 120,000 | debate | 6 | 1 | 0.665 [0.33, 0.95] | -0.013 [-0.14, 0.08] | 1.000 | 48,259 | 100% | dominated |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 2 | 1 | 0.906 [0.81, 1.00] |  |  | 11,513 | 0% | dominated |
| 30,000 | best_of_n | 2 | 1 | 0.938 [0.88, 1.00] | +0.031 [0.00, 0.06] | 1.000 | 16,561 | 100% | dominated |
| 30,000 | supervisor_worker | 2 | 1 | 1.000 [1.00, 1.00] | +0.094 [0.00, 0.19] | 1.000 | 8,081 | 0% | yes |
| 30,000 | debate | 2 | 1 | 0.914 [0.88, 0.95] | +0.007 [-0.05, 0.06] | 1.000 | 17,660 | 100% | dominated |
| 60,000 | single | 2 | 1 | 0.938 [0.88, 1.00] |  |  | 11,222 | 0% | dominated |
| 60,000 | best_of_n | 2 | 1 | 0.938 [0.88, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 28,283 | 100% | dominated |
| 60,000 | supervisor_worker | 2 | 1 | 0.405 [0.00, 0.81] | -0.533 [-0.88, -0.19] | 1.000 | 47,180 | 100% | dominated |
| 60,000 | debate | 2 | 1 | 0.969 [0.94, 1.00] | +0.031 [0.00, 0.06] | 1.000 | 34,137 | 100% | dominated |
| 120,000 | single | 2 | 1 | 1.000 [1.00, 1.00] |  |  | 23,542 | 0% | dominated |
| 120,000 | best_of_n | 2 | 1 | 0.906 [0.81, 1.00] | -0.094 [-0.19, 0.00] | 1.000 | 39,840 | 50% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.826 [0.71, 0.94] | -0.174 [-0.29, -0.06] | 1.000 | 102,333 | 100% | dominated |
| 120,000 | debate | 2 | 1 | 0.844 [0.69, 1.00] | -0.156 [-0.31, 0.00] | 1.000 | 61,910 | 100% | dominated |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 2 | 1 | 1.000 [1.00, 1.00] |  |  | 11,913 | 50% | dominated |
| 30,000 | best_of_n | 2 | 1 | 0.841 [0.68, 1.00] | -0.159 [-0.32, 0.00] | 1.000 | 10,443 | 100% | dominated |
| 30,000 | supervisor_worker | 2 | 1 | 1.000 [1.00, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 18,291 | 50% | dominated |
| 30,000 | debate | 2 | 1 | 1.000 [1.00, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 15,202 | 100% | dominated |
| 60,000 | single | 2 | 1 | 1.000 [1.00, 1.00] |  |  | 5,548 | 0% | yes |
| 60,000 | best_of_n | 2 | 1 | 1.000 [1.00, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 20,883 | 100% | dominated |
| 60,000 | supervisor_worker | 2 | 1 | 0.615 [0.36, 0.87] | -0.385 [-0.64, -0.13] | 1.000 | 10,040 | 0% | dominated |
| 60,000 | debate | 2 | 1 | 1.000 [1.00, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 27,358 | 100% | dominated |
| 120,000 | single | 2 | 1 | 0.933 [0.87, 1.00] |  |  | 7,128 | 0% | dominated |
| 120,000 | best_of_n | 2 | 1 | 0.777 [0.60, 0.95] | -0.156 [-0.27, -0.05] | 1.000 | 26,243 | 0% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.786 [0.77, 0.80] | -0.147 [-0.23, -0.07] | 1.000 | 10,316 | 0% | dominated |
| 120,000 | debate | 2 | 1 | 1.000 [1.00, 1.00] | +0.067 [0.00, 0.13] | 1.000 | 36,433 | 100% | dominated |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 2 | 1 | 0.100 [0.00, 0.20] |  |  | 11,357 | 50% | dominated |
| 30,000 | best_of_n | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 9,921 | 100% | yes |
| 30,000 | supervisor_worker | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 10,587 | 50% | dominated |
| 30,000 | debate | 2 | 1 | 0.100 [0.00, 0.20] | +0.000 [0.00, 0.00] | 1.000 | 14,588 | 100% | dominated |
| 60,000 | single | 2 | 1 | 0.100 [0.00, 0.20] |  |  | 28,966 | 50% | dominated |
| 60,000 | best_of_n | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 22,950 | 100% | dominated |
| 60,000 | supervisor_worker | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 46,036 | 100% | dominated |
| 60,000 | debate | 2 | 1 | 0.100 [0.00, 0.20] | +0.000 [0.00, 0.00] | 1.000 | 23,554 | 100% | dominated |
| 120,000 | single | 2 | 1 | 0.100 [0.00, 0.20] |  |  | 12,656 | 0% | dominated |
| 120,000 | best_of_n | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 33,082 | 50% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 79,728 | 50% | dominated |
| 120,000 | debate | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 46,433 | 100% | dominated |

## Projection: tasks needed to detect a difference (not a result)

From the spread (SD) of each topology's per-task score difference to Single in these runs; n = ((1.96 + 0.84) x SD / delta)^2.

| Benchmark | Cap | Topology | Tasks observed | SD of difference | n for delta 0.10 | n for delta 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| classeval_pro | 30,000 | best_of_n | 6 | 0.149 | 18 | 70 |
| classeval_pro | 30,000 | supervisor_worker | 6 | 0.079 | 5 | 20 |
| classeval_pro | 30,000 | debate | 6 | 0.035 | 1 | 4 |
| classeval_pro | 60,000 | best_of_n | 6 | 0.041 | 2 | 6 |
| classeval_pro | 60,000 | supervisor_worker | 6 | 0.383 | 116 | 461 |
| classeval_pro | 60,000 | debate | 6 | 0.026 | 1 | 3 |
| classeval_pro | 120,000 | best_of_n | 6 | 0.135 | 15 | 58 |
| classeval_pro | 120,000 | supervisor_worker | 6 | 0.143 | 17 | 65 |
| classeval_pro | 120,000 | debate | 6 | 0.158 | 20 | 79 |

