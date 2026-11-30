# Results

## classeval_pro

30 tasks; 9 saturated (every topology >= 0.95 or <= 0.05 at every cap): classeval_pro/0, classeval_pro/108, classeval_pro/15, classeval_pro/46, classeval_pro/58, classeval_pro/72, classeval_pro/76, classeval_pro/92, classeval_pro/93.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | supervisor_worker | 30 | 1 | 0.737 [0.61, 0.85] |  |  | 81,966 | 23% | yes |
| 300,000 | debate | 30 | 1 | 0.729 [0.61, 0.84] |  |  | 109,136 | 43% | dominated |

### large

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | supervisor_worker | 10 | 1 | 0.790 [0.58, 0.94] |  |  | 74,903 | 10% | yes |
| 300,000 | debate | 10 | 1 | 0.830 [0.62, 0.97] |  |  | 108,965 | 40% | yes |

### medium

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | supervisor_worker | 10 | 1 | 0.741 [0.50, 0.94] |  |  | 77,593 | 30% | yes |
| 300,000 | debate | 10 | 1 | 0.782 [0.62, 0.92] |  |  | 109,083 | 30% | yes |

### small

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | supervisor_worker | 10 | 1 | 0.682 [0.46, 0.88] |  |  | 93,402 | 30% | yes |
| 300,000 | debate | 10 | 1 | 0.574 [0.34, 0.79] |  |  | 109,359 | 60% | dominated |

