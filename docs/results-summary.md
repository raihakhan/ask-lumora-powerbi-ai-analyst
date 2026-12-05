# Results: before and after making the model AI-ready

Agent: gpt-6-luna (reasoning effort low) through Microsoft's Power BI Modeling MCP server (read-only while answering).
Every setup was run 3 times. Correct answers come from Project 1's source CSV files. Marking rules: [01-implementation-plan.md](../01-implementation-plan.md).

## Headline

| Setup | Set A: 40 test questions | Set B: 20 unseen | Set C: 20 unseen (round 2) |
|---|---|---|---|
| Before: original model, basic instructions | 81% | 83% | not run |
| Round 1: model fixes only | 88% | not run | not run |
| Round 1: model fixes + analyst instructions | 96% | 100% | 89% (2 runs) |
| **Round 2: refunds linked to campaigns + revised instructions** | **99%** | **97%** | **100%** |

**Across all 240 round 2 answers: 237 correct (98.8%), and no made-up names or numbers.** The 3 wrong answers: twice the agent said a figure was blank when the data exists (B01, B08, one run each), and once a query failed and it gave no answer (A38).

Before any fix, about 1 answer in 5 was wrong. After round 2, about 1 in 80.

Runs (correct answers): set A before 32, 31, 34; round 1 model only 34, 34, 37; round 1 38, 39, 38; round 2 40, 39, 40. Set B before 18, 16, 16; round 1 20, 20, 20; round 2 20, 19, 19. Set C round 1 18, 18 (the third run crashed on a printing bug in my program); round 2 20, 20, 20.

Cost: about $0.001 per question. 35 to 45 seconds per question.

## Round 1 changes

**Model** ([tools/make_ai_ready.py](../tools/make_ai_ready.py)): a model description with the data range; descriptions on 12 tables, 23 columns and 62 measures; measures in display folders; a unique `Customer Label` (name + ID).

**Agent instructions** (`ai_ready` in [agent/ask.py](../agent/ask.py)): 10 general analyst rules.

| Before | After round 1 |
|---|---|
| "Best customer" added up 46 different people called Lily White | Ranked by customer ID |
| Counted the blank campaign row as a money-losing campaign | Fixed |
| Reported $0 for 2024, TikTok and Germany instead of "no data" | Says "blank, not $0" |
| Accepted a false premise and invented a figure | Checks the premise first |
| Did not say which profit, rate or period it used | Names the measure, period and the alternative |

## Round 2 changes

Set C was written, with its answers, before any round 2 change.

1. **Model fix** ([tools/make_ai_ready_round2.py](../tools/make_ai_ready_round2.py)): returns are now linked to the campaign of their original order (a hidden `Returns[campaign_id]` and a relationship to `Campaign`). Before, "Net Profit by campaign" subtracted every refund in the store from each campaign: Google | Search | Brand showed -$461,012; it is really +$112,204. The store's total net profit is unchanged. This also corrects campaign profit in the dashboard itself.
2. **Instructions** (`ai_ready_v2`): rule 5 rewritten so "last month" means the latest month with data (round 1 made the agent pick September); new rule 11, every name and number must come from a query result; new rule 12, check every filter in the question was applied.

| Problem after round 1 | After round 2 |
|---|---|
| "Last month" answered with September in all runs | October in all runs |
| Campaign net profit wrong by hundreds of thousands | Matches the source data |
| Invented 5 campaign names (1 run) | No invented names or numbers in 240 answers |
| Meta ROAS given without the Meta filter (1 run) | Not repeated |

## Scoring changes, disclosed

- A headline figure of "$0" for something that is not in the data counts as wrong (decided during the first marking).
- A percentage correctly rounded to one decimal place counts as right (4.0% for 4.04%). Added after round 2's first marking; all runs were re-scored with it and only one answer changed (set C, round 1).
- Non-numeric answers were marked by Claude using the written rules; reasons are in each `marks.json`.

## Limits

Synthetic data from one fictional store; one AI model; 3 runs per setup; Microsoft's MCP server is in preview. Set B was seen before round 2, so for round 2 only set C is truly unseen.
