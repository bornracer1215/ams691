# Results

## livesqlbench

2 tasks; 2 saturated (every topology >= 0.95 or <= 0.05 at every cap): livesqlbench/credit_10, livesqlbench/cybermarket_5.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 2 | 1 | 0.000 [0.00, 0.00] |  |  | 109,252 | 100% | dominated |
| 120,000 | best_of_n | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 81,062 | 100% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 111,980 | 100% | dominated |
| 120,000 | debate | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 73,158 | 100% | yes |
| 300,000 | single | 2 | 1 | 0.000 [0.00, 0.00] |  |  | 286,288 | 100% | dominated |
| 300,000 | best_of_n | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 227,400 | 100% | dominated |
| 300,000 | supervisor_worker | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 292,420 | 100% | dominated |
| 300,000 | debate | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 136,393 | 100% | dominated |

### moderate

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 2 | 1 | 0.000 [0.00, 0.00] |  |  | 109,252 | 100% | dominated |
| 120,000 | best_of_n | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 81,062 | 100% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 111,980 | 100% | dominated |
| 120,000 | debate | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 73,158 | 100% | yes |
| 300,000 | single | 2 | 1 | 0.000 [0.00, 0.00] |  |  | 286,288 | 100% | dominated |
| 300,000 | best_of_n | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 227,400 | 100% | dominated |
| 300,000 | supervisor_worker | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 292,420 | 100% | dominated |
| 300,000 | debate | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 136,393 | 100% | dominated |


## Caveats

- Same setup as runs/pilot-qwen-livesql (Qwen3.5-9B via OpenRouter, DeepInfra bf16, thinking off, seed 0) on its two moderate tasks only, with --max-steps 100 (was 20) and knowledge_definition finding entries by their full form without the trailing abbreviation. Caps 120k and 300k.
- No agent reached 100 steps (step_halts 0): at most 31 at 120k, 54 at 300k. Forced answers came from the budget check (the next step plus a final answer no longer fit), which is not traced as a halt.
- No knowledge lookup failed at either cap (100 of 186 failed in the 20-step run).
- 0/16. Most answers use columns that do not exist (debincratio or customer_id on the wrong table). At 300k, Single looped: on credit_10 it made 52 knowledge_definition calls for only 5 distinct names and never opened the schema; on cybermarket_5, 38 calls. Supervisor-Worker on cybermarket_5 ran 47 sql queries and came close (the MSI formula is right) but its final answer has a syntax error.
