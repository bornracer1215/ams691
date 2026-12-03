# LiveSQLBench: 12 vetted tasks

`VETTED` in `src/dop/tasks/livesqlbench/__init__.py`. Run them with

    python -m dop.batch --benchmark livesqlbench --task-ids gaming_4,cybermarket_4,museum_6,disaster_1,cybermarket_5,disaster_2,cross_db_1,robot_4,cross_db_8,museum_1,gaming_8,insider_4 ...

| Tier | Tasks |
|---|---|
| Simple | gaming_4, cybermarket_4, museum_6, disaster_1 |
| Moderate | cybermarket_5, disaster_2, cross_db_1, robot_4 |
| Challenging | cross_db_8, museum_1, gaming_8, insider_4 |

insider_4 is outside the 60-task `SUBSET` (too few of its Challenging tasks were clean); `load_ids()` loads it, and `--task-ids` uses that.

## How each was checked

1. **Against the knowledge base.** The gold SQL, read against every knowledge entry the question uses and the entries those build on: same formula, thresholds, mappings and filters, and nothing the knowledge base does not say (an invented default, a /100, a COALESCE to 0).
2. **On the database.** The gold query run on the SQLite file: rows returned; no duplicate rows from a fan-out join; no `LIMIT` without `ORDER BY` cutting a larger result; ties at a cutoff; no integer column divided by an integer (SQLite truncates); join type (INNER vs LEFT) does not change the result.
3. **Through our grader.** The gold, submitted as an answer, scores 1.0.
4. **Against a model.** DeepSeek V4.1 Flash ran all four topologies at 300k with 100 steps (`runs/pilot-deepseek-livesql`). Every failure was traced to the model: a typo, a truncated or junk answer, an extra column, a different formula, unrequested rounding or trimming. When several topologies agree with each other but not with the gold, the gold is suspect (that is how credit_10 and disaster_7 were caught).

## DeepSeek V4.1 Flash on the 12 (300k, 100 steps, seed 0)

| Task | Tier | Single | Best-of-N | Supervisor-Worker | Debate |
|---|---|---|---|---|---|
| gaming_4 | simple | 0 | 1 | 1 | 1 |
| cybermarket_4 | simple | 1 | 1 | 0 | 1 |
| museum_6 | simple | 1 | 1 | 0 | 1 |
| disaster_1 | simple | 1 | 1 | 1 | 1 |
| cybermarket_5 | moderate | 1 | 0 | 1 | 1 |
| disaster_2 | moderate | 1 | 0 | 1 | 1 |
| cross_db_1 | moderate | 1 | 0 | 1 | 1 |
| robot_4 | moderate | 0 | 0 | 0 | 1 |
| cross_db_8 | challenging | 0 | 1 | 0 | 0 |
| museum_1 | challenging | 0 | 1 | 1 | 1 |
| gaming_8 | challenging | 1 | 0 | 1 | 0 |
| insider_4 | challenging | 1 | 1 | 1 | 1 |
| **Solved** | | **8/12** | **7/12** | **8/12** | **10/12** |

By tier: simple 13/16, moderate 10/16, challenging 10/16. Mean tokens: Single 111k, Best-of-N 162k, Supervisor-Worker 161k, Debate 122k.

Best-of-N had a correct sample on 10 of the 12 (oracle pass@3) but its USC judge picked a wrong one on cross_db_1, cybermarket_5 and disaster_2.

## Strict grading to keep in mind

These are upstream's rules, applied to every topology alike:

- Columns must match: an extra column fails (Best-of-N on cross_db_1).
- Float columns are compared exactly unless the task asks for rounding; rounding when not asked can fail, here by changing the order of ties (robot_4).
- Some ID columns are CHAR padded with spaces (museum, cross_db); an answer that trims them fails (Supervisor-Worker on museum_6).
- Upstream splits statements on `;`, also inside SQL comments.

robot_4 is a weaker test than the others: its gold marks all 100 robots NORMAL, so the classification column checks little.

## Flagged after the 120k run: three tasks to replace

The 120k run (`runs/pilot-deepseek-livesql`, cap 120000) found gold problems the checks above missed:

- **cross_db_1, cross_db_8**: the question asks for the "flow ID". The gold returns DataFlow.RecordRegistry, the primary key; the column meanings describe FlowTag as "previously 'DataFlowID'". Answers returning FlowTag with otherwise identical rows fail (5 runs across both caps). The same ambiguity got fake_2 rejected.
- **robot_4**: sorted by CSI with no tie-breaker; three pairs in the top 100 have exactly equal CSI, and the grader compares rows in order. A correct answer can fail on tie order (Best-of-N at 120k).

Check to add for replacements: every ID column the question could mean, and exact ties in every ORDER BY key the grader compares in order.

## Rejected, with the reason

| Task | Tier | Reason |
|---|---|---|
| alien_2 | simple | Gold computes a variance where the question asks for a standard deviation |
| archeology_1 | simple | Gold computes (10/ratio × 5)^1.5, not (10/SRI)^1.5 with SRI = ratio × 5; drops SCE's overlap term |
| crypto_1 | simple | "Most recent" taken by row id; two snapshots share the latest timestamp |
| credit_10 | moderate | Knowledge base defines Net Worth as the stored networth column, which disagrees with the gold's totassets − totliabs; gold's customer ID is clientref |
| fake_2 | moderate | "Account ID" is ambiguous: accindex (primary key) or acctident (external id); gold uses acctident |
| archeology_7 | moderate | Quartile numbering depends on sort direction |
| insider_7 | moderate | A trader can fall in both groups |
| cross_db_6 | moderate | Month of which date: gold uses the remediation due date |
| mental_3 | moderate | Thresholds compared after rounding; RTI adds an ELSE 0 the knowledge base lacks |
| vaccine_4 | moderate | Joins the maintenance table twice; incident count per record, not per shipment |
| polar_1 | moderate | Gold's `CAST(... AS REAL(10,2))` is a PostgreSQL rounding that SQLite ignores; ranks depend on it |
| disaster_7 | challenging | Gold rounds CEE before ranking, so ties after rounding share a rank; a correct unrounded answer fails on 685 of 999 rows |
| fake_3, fake_6 | challenging | Gold divides botlikscore by 100; the knowledge base does not |
| robot_1, robot_3 | challenging | 671 safety fields are NULL; gold counts them as 0, which the knowledge base does not say |
| insider_1 | challenging | `LIMIT 100` without `ORDER BY` on a larger result; "past 12 months" measured from the latest review, not today |
| insider_10 | challenging | SAI weights and min-max scaling are not given in the knowledge base |
| polar_3 | challenging | Compares a JSON string exactly |
| vaccine_1 | challenging | `LIMIT 100` without `ORDER BY`; default scores for containers without data are invented |
| news_4 | challenging | Order inside a GROUP_CONCAT list is not fixed |
| archeology_8 | challenging | Gold invents a default of 1,000,000 points |
| mental_2 | challenging | "No applicable TAR" drops facilities whose TAR is a real 0; adds an ELSE 0 |
| mental_5 | challenging | "Most recent SSE" computed as the maximum |
| virtual_5 | challenging | Fans have up to 2 memberships and 2 interaction rows; the gold neither aggregates nor dedupes |
| virtual_7 | challenging | Over a million duplicate rows from a fan-out join; RRF reduced to the churn flag |
| solar_2 | challenging | Gold's MROI is (revenue loss − cost)/capacity; the knowledge base says RLR/MCE |
| solar_9 | challenging | Depends on today's date (`'now'`) |
| polar_5 | challenging | Classification thresholds not in the knowledge base |
| robot_8 | challenging | SUM over a join that repeats rows |
| museum_4 | challenging | BudgetRatio is not defined precisely enough to compute |
| cybermarket_8 | challenging | Gold leaves out one of the knowledge base's criteria ("frequently changing connection parameters") |
