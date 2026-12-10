# Results

## livesqlbench

4 tasks; 2 saturated (every topology >= 0.95 or <= 0.05 at every cap): livesqlbench/credit_10, livesqlbench/cybermarket_5.

### All tasks

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 4 | 1 | 0.000 [0.00, 0.00] |  |  | 48,024 | 100% | yes |
| 120,000 | best_of_n | 4 | 1 | 0.500 [0.00, 1.00] | +0.500 [0.00, 1.00] | 1.000 | 79,970 | 100% | yes |
| 120,000 | supervisor_worker | 4 | 1 | 0.250 [0.00, 0.75] | +0.250 [0.00, 0.75] | 1.000 | 77,601 | 100% | dominated |
| 120,000 | debate | 4 | 1 | 0.250 [0.00, 0.75] | +0.250 [0.00, 0.75] | 1.000 | 75,344 | 100% | yes |

### moderate

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 2 | 1 | 0.000 [0.00, 0.00] |  |  | 49,834 | 100% | yes |
| 120,000 | best_of_n | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 80,240 | 100% | dominated |
| 120,000 | supervisor_worker | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 81,160 | 100% | dominated |
| 120,000 | debate | 2 | 1 | 0.000 [0.00, 0.00] | +0.000 [0.00, 0.00] | 1.000 | 74,088 | 100% | dominated |

### simple

| Cap | Topology | Tasks | Seeds | Score [95% CI] | vs Single [95% CI] | p (Holm) | Tokens spent | Halted | Frontier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 120,000 | single | 2 | 1 | 0.000 [0.00, 0.00] |  |  | 46,214 | 100% | yes |
| 120,000 | best_of_n | 2 | 1 | 1.000 [1.00, 1.00] | +1.000 [1.00, 1.00] | 1.000 | 79,700 | 100% | yes |
| 120,000 | supervisor_worker | 2 | 1 | 0.500 [0.00, 1.00] | +0.500 [0.00, 1.00] | 1.000 | 74,042 | 100% | yes |
| 120,000 | debate | 2 | 1 | 0.500 [0.00, 1.00] | +0.500 [0.00, 1.00] | 1.000 | 76,600 | 100% | dominated |


## Caveats

- Qwen3.5-9B via OpenRouter, pinned to DeepInfra bf16 (not Viraj's vLLM), thinking off, seed 0, 2048-token replies.
- Tasks: gaming_4 and cybermarket_4 (simple), credit_10 and cybermarket_5 (moderate). alien_2 was left out (its gold computes a variance where the question asks for a standard deviation). Each chosen task's gold SQL matches the knowledge-base definitions, scores 1.0 through our grader and returns rows (2 to ~2,000).
- "Halted 100%" is the step limit, not the budget: no run ran out of tokens. 100 of Qwen's 186 knowledge_definition calls failed, because the tool needs the exact stored name, e.g. "Battery Efficiency Ratio (BER)" rather than "Battery Efficiency Ratio", and some names were malformed ("\nPerformance", "cybermarket|communication"). Every Single run spent its 20 steps on such lookups and answered without having looked at the schema. Gemini Flash Lite (runs/pilot_livesql) had 0 failed lookups in 69.
