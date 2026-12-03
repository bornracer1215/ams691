# Results

## livesqlbench

6 tasks; 1 saturated (every topology >= 0.95 or <= 0.05 at every cap): livesqlbench/credit_10.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 6 | 1 | 0.333 [0.00, 0.67] |  |  | 123,767 | 33% | yes |
| 300,000 | best_of_n | 6 | 1 | 0.667 [0.33, 1.00] | +0.333 [-0.33, 0.83] | 1.000 | 164,188 | 50% | dominated |
| 300,000 | supervisor_worker | 6 | 1 | 0.500 [0.17, 0.83] | +0.167 [-0.33, 0.67] | 1.000 | 141,280 | 67% | dominated |
| 300,000 | debate | 6 | 1 | 0.667 [0.33, 1.00] | +0.333 [0.00, 0.67] | 1.000 | 124,528 | 83% | yes |

### challenging

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 2 | 1 | 0.000 [0.00, 0.00] |  |  | 291,117 | 100% | dominated |
| 300,000 | best_of_n | 2 | 1 | 1.000 [1.00, 1.00] | +1.000 [1.00, 1.00] | 1.000 | 184,731 | 50% | yes |
| 300,000 | supervisor_worker | 2 | 1 | 0.500 [0.00, 1.00] | +0.500 [0.00, 1.00] | 1.000 | 228,084 | 100% | dominated |
| 300,000 | debate | 2 | 1 | 0.500 [0.00, 1.00] | +0.500 [0.00, 1.00] | 1.000 | 158,394 | 100% | yes |

### moderate

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 2 | 1 | 0.500 [0.00, 1.00] |  |  | 50,066 | 0% | yes |
| 300,000 | best_of_n | 2 | 1 | 0.000 [0.00, 0.00] | -0.500 [-1.00, 0.00] | 1.000 | 173,123 | 50% | dominated |
| 300,000 | supervisor_worker | 2 | 1 | 0.500 [0.00, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 128,522 | 100% | dominated |
| 300,000 | debate | 2 | 1 | 0.500 [0.00, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 120,335 | 100% | dominated |

### simple

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 2 | 1 | 0.500 [0.00, 1.00] |  |  | 30,116 | 0% | yes |
| 300,000 | best_of_n | 2 | 1 | 1.000 [1.00, 1.00] | +0.500 [0.00, 1.00] | 1.000 | 134,708 | 50% | dominated |
| 300,000 | supervisor_worker | 2 | 1 | 0.500 [0.00, 1.00] | +0.000 [-1.00, 1.00] | 1.000 | 67,232 | 0% | dominated |
| 300,000 | debate | 2 | 1 | 1.000 [1.00, 1.00] | +0.500 [0.00, 1.00] | 1.000 | 94,853 | 50% | yes |


## Caveats

- DeepSeek V4.1 Flash via OpenRouter, pinned to DeepInfra fp8 (as the ClassEval pilot), thinking off, seed 0, 2048-token replies, cap 300k, --max-steps 100.
- Tasks: gaming_4, cybermarket_4 (simple); credit_10, cybermarket_5 (moderate), as in the Qwen pilots; cross_db_8, museum_1 (challenging), whose gold SQL matches the knowledge base, scores 1.0 through our grader and returns rows (5 and 1).
- credit_10 is not a clean task, though it passed those checks. The knowledge base defines Net Worth as "totassets - totliabs = networth"; the gold computes totassets - totliabs, but the stored networth column disagrees with it, and the gold reports clientref as the customer ID. All four topologies used the stored column and core_record's own key, returning the same 3 customers to the gold's 2. Drop or replace it.
- No agent reached 100 steps (step_halts 0; at most 52, Single on cross_db_8).
- Of the 11 failures: credit_10 (4, above); final answers with typos the tested SQL did not have, e.g. "datapflow" for dataflow (Supervisor-Worker on cross_db_8), or that repeated typos from testing ("venders", Best-of-N on cybermarket_5); a truncated answer with no FROM clause (Single on gaming_4); the rest return the wrong rows. Single's museum_1 answer has a semicolon inside an SQL comment, which upstream's statement splitter breaks on; with comments removed it still scores 0.
