# Results

## classeval_pro

6 tasks; 3 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/0, classeval_pro/31, classeval_pro/46.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 6 | 1 | 0.684 [0.36, 0.97] |  |  | 28,446 | 0% | yes |
| 300,000 | best_of_n | 6 | 1 | 0.675 [0.34, 0.96] | -0.009 [-0.09, 0.07] | 1.000 | 42,070 | 17% | dominated |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 2 | 1 | 0.969 [0.94, 1.00] |  |  | 8,068 | 0% | yes |
| 300,000 | best_of_n | 2 | 1 | 0.875 [0.75, 1.00] | -0.094 [-0.19, 0.00] | 1.000 | 69,208 | 50% | dominated |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 2 | 1 | 0.933 [0.87, 1.00] |  |  | 5,338 | 0% | yes |
| 300,000 | best_of_n | 2 | 1 | 1.000 [1.00, 1.00] | +0.067 [0.00, 0.13] | 1.000 | 23,079 | 0% | yes |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 2 | 1 | 0.150 [0.00, 0.30] |  |  | 71,934 | 0% | dominated |
| 300,000 | best_of_n | 2 | 1 | 0.150 [0.00, 0.30] | +0.000 [0.00, 0.00] | 1.000 | 33,923 | 0% | yes |

