# Results

## classeval_pro

6 tasks; 2 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/0, classeval_pro/46.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 6 | 1 | 0.624 [0.31, 0.91] |  |  | 14,036 | 17% | dominated |
| 30,000 | best_of_n | 6 | 1 | 0.629 [0.30, 0.93] | +0.004 [-0.10, 0.10] | 1.000 | 11,756 | 100% | yes |
| 30,000 | supervisor_worker | 6 | 1 | 0.676 [0.35, 0.95] | +0.052 [-0.01, 0.12] | 0.500 | 20,201 | 100% | yes |
| 30,000 | debate | 6 | 1 | 0.717 [0.38, 1.00] | +0.092 [0.03, 0.16] | 0.375 | 22,162 | 100% | yes |
| 60,000 | single | 6 | 1 | 0.647 [0.32, 0.95] |  |  | 30,059 | 50% | dominated |
| 60,000 | best_of_n | 6 | 1 | 0.681 [0.35, 0.96] | +0.034 [-0.03, 0.09] | 1.000 | 26,150 | 83% | dominated |
| 60,000 | supervisor_worker | 6 | 1 | 0.690 [0.33, 0.99] | +0.043 [0.00, 0.09] | 1.000 | 38,648 | 67% | dominated |
| 60,000 | debate | 6 | 1 | 0.658 [0.33, 0.96] | +0.012 [-0.03, 0.07] | 1.000 | 26,904 | 100% | dominated |
| 120,000 | single | 6 | 1 | 0.506 [0.17, 0.84] |  |  | 13,344 | 0% | dominated |
| 120,000 | best_of_n | 6 | 1 | 0.658 [0.33, 0.96] | +0.153 [-0.03, 0.42] | 1.000 | 39,567 | 50% | dominated |
| 120,000 | supervisor_worker | 6 | 1 | 0.535 [0.17, 0.87] | +0.029 [-0.05, 0.13] | 1.000 | 65,449 | 67% | dominated |
| 120,000 | debate | 6 | 1 | 0.765 [0.45, 0.98] | +0.259 [0.04, 0.49] | 0.750 | 65,657 | 100% | yes |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 2 | 1 | 0.875 [0.75, 1.00] |  |  | 8,416 | 0% | yes |
| 30,000 | best_of_n | 2 | 1 | 0.969 [0.94, 1.00] | +0.094 [0.00, 0.19] | 1.000 | 15,019 | 100% | yes |
| 30,000 | supervisor_worker | 2 | 1 | 0.969 [0.94, 1.00] | +0.094 [0.00, 0.19] | 1.000 | 22,610 | 100% | dominated |
| 30,000 | debate | 2 | 1 | 1.000 [1.00, 1.00] | +0.125 [0.00, 0.25] | 1.000 | 23,518 | 100% | yes |
| 60,000 | single | 2 | 1 | 0.906 [0.81, 1.00] |  |  | 28,060 | 50% | dominated |
| 60,000 | best_of_n | 2 | 1 | 0.938 [0.88, 1.00] | +0.031 [0.00, 0.06] | 1.000 | 29,143 | 100% | dominated |
| 60,000 | supervisor_worker | 2 | 1 | 0.969 [0.94, 1.00] | +0.062 [0.00, 0.12] | 1.000 | 52,948 | 100% | dominated |
| 60,000 | debate | 2 | 1 | 0.875 [0.75, 1.00] | -0.031 [-0.06, 0.00] | 1.000 | 33,789 | 100% | dominated |
| 120,000 | single | 2 | 1 | 0.500 [0.00, 1.00] |  |  | 8,766 | 0% | dominated |
| 120,000 | best_of_n | 2 | 1 | 0.875 [0.75, 1.00] | +0.375 [0.00, 0.75] | 1.000 | 39,726 | 50% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.500 [0.00, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 47,618 | 50% | dominated |
| 120,000 | debate | 2 | 1 | 0.844 [0.69, 1.00] | +0.344 [0.00, 0.69] | 1.000 | 56,902 | 100% | dominated |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 2 | 1 | 0.898 [0.86, 0.93] |  |  | 21,876 | 50% | dominated |
| 30,000 | best_of_n | 2 | 1 | 0.818 [0.64, 1.00] | -0.080 [-0.23, 0.07] | 1.000 | 10,424 | 100% | dominated |
| 30,000 | supervisor_worker | 2 | 1 | 0.911 [0.87, 0.95] | +0.012 [-0.07, 0.09] | 1.000 | 17,504 | 100% | yes |
| 30,000 | debate | 2 | 1 | 1.000 [1.00, 1.00] | +0.102 [0.07, 0.14] | 1.000 | 19,535 | 100% | yes |
| 60,000 | single | 2 | 1 | 0.933 [0.87, 1.00] |  |  | 33,158 | 50% | dominated |
| 60,000 | best_of_n | 2 | 1 | 0.955 [0.91, 1.00] | +0.021 [-0.09, 0.13] | 1.000 | 21,016 | 50% | dominated |
| 60,000 | supervisor_worker | 2 | 1 | 1.000 [1.00, 1.00] | +0.067 [0.00, 0.13] | 1.000 | 25,071 | 50% | dominated |
| 60,000 | debate | 2 | 1 | 1.000 [1.00, 1.00] | +0.067 [0.00, 0.13] | 1.000 | 24,024 | 100% | dominated |
| 120,000 | single | 2 | 1 | 0.867 [0.73, 1.00] |  |  | 9,050 | 0% | yes |
| 120,000 | best_of_n | 2 | 1 | 1.000 [1.00, 1.00] | +0.133 [0.00, 0.27] | 1.000 | 29,334 | 50% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.955 [0.91, 1.00] | +0.088 [-0.09, 0.27] | 1.000 | 52,255 | 100% | dominated |
| 120,000 | debate | 2 | 1 | 1.000 [1.00, 1.00] | +0.133 [0.00, 0.27] | 1.000 | 64,008 | 100% | dominated |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 30,000 | single | 2 | 1 | 0.100 [0.00, 0.20] |  |  | 11,816 | 0% | dominated |
| 30,000 | best_of_n | 2 | 1 | 0.100 [0.00, 0.20] | +0.000 [0.00, 0.00] | 1.000 | 9,826 | 100% | yes |
| 30,000 | supervisor_worker | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 20,488 | 100% | yes |
| 30,000 | debate | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 23,432 | 100% | dominated |
| 60,000 | single | 2 | 1 | 0.100 [0.00, 0.20] |  |  | 28,958 | 50% | dominated |
| 60,000 | best_of_n | 2 | 1 | 0.150 [0.00, 0.30] | +0.050 [0.00, 0.10] | 1.000 | 28,292 | 100% | dominated |
| 60,000 | supervisor_worker | 2 | 1 | 0.100 [0.00, 0.20] | +0.000 [0.00, 0.00] | 1.000 | 37,924 | 50% | dominated |
| 60,000 | debate | 2 | 1 | 0.100 [0.00, 0.20] | +0.000 [0.00, 0.00] | 1.000 | 22,900 | 100% | dominated |
| 120,000 | single | 2 | 1 | 0.150 [0.00, 0.30] |  |  | 22,216 | 0% | dominated |
| 120,000 | best_of_n | 2 | 1 | 0.100 [0.00, 0.20] | -0.050 [-0.10, 0.00] | 1.000 | 49,642 | 50% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.150 [0.00, 0.30] | +0.000 [0.00, 0.00] | 1.000 | 96,474 | 50% | dominated |
| 120,000 | debate | 2 | 1 | 0.450 [0.00, 0.90] | +0.300 [0.00, 0.60] | 1.000 | 76,060 | 100% | yes |

## Projection: tasks needed to detect a difference (not a result)

From the spread (SD) of each topology's per-task score difference to Single in these runs; n = ((1.96 + 0.84) x SD / delta)^2.

| Benchmark | Cap | Topology | Tasks observed | SD of difference | n for delta 0.10 | n for delta 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| classeval_pro | 30,000 | best_of_n | 6 | 0.135 | 15 | 58 |
| classeval_pro | 30,000 | supervisor_worker | 6 | 0.091 | 7 | 27 |
| classeval_pro | 30,000 | debate | 6 | 0.094 | 7 | 28 |
| classeval_pro | 60,000 | best_of_n | 6 | 0.081 | 6 | 21 |
| classeval_pro | 60,000 | supervisor_worker | 6 | 0.067 | 4 | 14 |
| classeval_pro | 60,000 | debate | 6 | 0.065 | 4 | 14 |
| classeval_pro | 120,000 | best_of_n | 6 | 0.317 | 80 | 317 |
| classeval_pro | 120,000 | supervisor_worker | 6 | 0.122 | 12 | 47 |
| classeval_pro | 120,000 | debate | 6 | 0.317 | 79 | 315 |

