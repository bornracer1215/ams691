# DeepSeek V4.1 Flash on LiveSQLBench: the 12 vetted tasks

The vetted tasks and how they were checked are in `runs/livesql-vetting.md`. The tables below leave out credit_10, fake_2 and disaster_7, whose gold is flawed (their runs are still in this directory and in results.csv).


## livesqlbench

12 tasks; 2 saturated (every topology >= 0.95 or <= 0.05 at every cap): livesqlbench/disaster_1, livesqlbench/insider_4.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 12 | 1 | 0.667 [0.42, 0.92] |  |  | 110,659 | 25% | yes |
| 300,000 | best_of_n | 12 | 1 | 0.583 [0.33, 0.83] | -0.083 [-0.50, 0.33] | 1.000 | 162,211 | 67% | dominated |
| 300,000 | supervisor_worker | 12 | 1 | 0.667 [0.42, 0.92] | +0.000 [-0.33, 0.33] | 1.000 | 161,294 | 58% | dominated |
| 300,000 | debate | 12 | 1 | 0.833 [0.58, 1.00] | +0.167 [-0.17, 0.50] | 1.000 | 121,983 | 75% | yes |

### challenging

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 4 | 1 | 0.500 [0.00, 1.00] |  |  | 251,584 | 75% | dominated |
| 300,000 | best_of_n | 4 | 1 | 0.750 [0.25, 1.00] | +0.250 [-0.50, 1.00] | 1.000 | 203,535 | 75% | yes |
| 300,000 | supervisor_worker | 4 | 1 | 0.750 [0.25, 1.00] | +0.250 [0.00, 0.75] | 1.000 | 226,566 | 75% | dominated |
| 300,000 | debate | 4 | 1 | 0.500 [0.00, 1.00] | +0.000 [-0.75, 0.75] | 1.000 | 167,524 | 100% | yes |

### moderate

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 4 | 1 | 0.750 [0.25, 1.00] |  |  | 53,948 | 0% | yes |
| 300,000 | best_of_n | 4 | 1 | 0.000 [0.00, 0.00] | -0.750 [-1.00, -0.25] | 0.750 | 187,866 | 100% | dominated |
| 300,000 | supervisor_worker | 4 | 1 | 0.750 [0.25, 1.00] | +0.000 [0.00, 0.00] | 1.000 | 137,840 | 75% | dominated |
| 300,000 | debate | 4 | 1 | 1.000 [1.00, 1.00] | +0.250 [0.00, 0.75] | 1.000 | 117,571 | 100% | yes |

### simple

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | single | 4 | 1 | 0.750 [0.25, 1.00] |  |  | 26,446 | 0% | yes |
| 300,000 | best_of_n | 4 | 1 | 1.000 [1.00, 1.00] | +0.250 [0.00, 0.75] | 1.000 | 95,231 | 25% | dominated |
| 300,000 | supervisor_worker | 4 | 1 | 0.500 [0.00, 1.00] | -0.250 [-1.00, 0.50] | 1.000 | 119,478 | 25% | dominated |
| 300,000 | debate | 4 | 1 | 1.000 [1.00, 1.00] | +0.250 [0.00, 0.75] | 1.000 | 80,854 | 25% | yes |


## Caveats

- DeepSeek V4.1 Flash via OpenRouter, pinned to DeepInfra fp8, thinking off, seed 0, 2048-token replies, cap 300k, --max-steps 100. One seed and 12 tasks: no difference here is significant (every Holm p >= 0.75).
- No agent hit the step limit, the budget or the context window (step, budget and context halts all 0); the most any run spent was 294k.
- Every failure was traced to the model, not the gold: typos in the final SQL ("datapflow", "venders", "scorded"), a truncated answer with no FROM, junk answers ("SELECT 1", "#include"), an extra column (Best-of-N on cross_db_1), trimmed CHAR-padded IDs (Supervisor-Worker on museum_6), unrequested rounding that reorders ties (Single and Best-of-N on robot_4), and a different IRS formula (Debate on gaming_8).
- Best-of-N had a correct sample on 10 of 12 tasks but its judge chose a wrong one on cross_db_1, cybermarket_5 and disaster_2 (candidate scores [0,0,1], [1,0,0], [1,0,0]). That is why it scores 0 on moderate; some selected answers start with prose before the SQL.
- robot_4's gold marks all 100 robots NORMAL, so it tests the classification weakly.

## The first 6-task run

gaming_4, cybermarket_4, credit_10, cybermarket_5, cross_db_8 and museum_1. Notes from it:

- DeepSeek V4.1 Flash via OpenRouter, pinned to DeepInfra fp8 (as the ClassEval pilot), thinking off, seed 0, 2048-token replies, cap 300k, --max-steps 100.
- Tasks: gaming_4, cybermarket_4 (simple); credit_10, cybermarket_5 (moderate), as in the Qwen pilots; cross_db_8, museum_1 (challenging), whose gold SQL matches the knowledge base, scores 1.0 through our grader and returns rows (5 and 1).
- credit_10 is not a clean task, though it passed those checks. The knowledge base defines Net Worth as "totassets - totliabs = networth"; the gold computes totassets - totliabs, but the stored networth column disagrees with it, and the gold reports clientref as the customer ID. All four topologies used the stored column and core_record's own key, returning the same 3 customers to the gold's 2. Drop or replace it.
- No agent reached 100 steps (step_halts 0; at most 52, Single on cross_db_8).
- Of the 11 failures: credit_10 (4, above); final answers with typos the tested SQL did not have, e.g. "datapflow" for dataflow (Supervisor-Worker on cross_db_8), or that repeated typos from testing ("venders", Best-of-N on cybermarket_5); a truncated answer with no FROM clause (Single on gaming_4); the rest return the wrong rows. Single's museum_1 answer has a semicolon inside an SQL comment, which upstream's statement splitter breaks on; with comments removed it still scores 0.
