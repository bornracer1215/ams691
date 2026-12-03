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

### moderate

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 2 | 1 | 0.000 [0.00, 0.00] |  |  | 109,252 | 100% | dominated |
| 120,000 | best_of_n | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 81,062 | 100% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 111,980 | 100% | dominated |
| 120,000 | debate | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 73,158 | 100% | yes |


## Caveats

- Same setup as runs/pilot-qwen-livesql (Qwen3.5-9B via OpenRouter, DeepInfra bf16, thinking off, seed 0, 120k), on its two moderate tasks only, with two changes: --max-steps 100 (was 20), and knowledge_definition finds entries by their full form without the trailing abbreviation.
- No agent reached 100 steps (step_halts 0); the most any agent took was 31. Every forced answer came from the budget check instead (the next step plus a final answer no longer fit), which is not traced as a halt, so it shows as halted with no step or budget halts.
- No knowledge lookup failed (0 of 75; 100 of 186 failed in the 20-step run).
- Still 0/8. Most answers use columns that do not exist (e.g. debincratio on the wrong table): 7 of 8 runs made 0-2 sql calls before answering. Single on credit_10 read 29 knowledge definitions and never opened the schema.
