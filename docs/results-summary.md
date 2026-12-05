# Results: before and after making the model AI-ready (5 Dec 2026)

Agent: gpt-6-luna (reasoning effort low) through Microsoft's Power BI Modeling MCP server (read-only while answering).
Each setup was run 3 times. Correct answers come from Project 1's source CSV files. Marking rules: [01-implementation-plan.md](../01-implementation-plan.md).

| Setup | Set A: 40 questions (avg of 3 runs) | Set B: 20 unseen questions (avg of 3 runs) |
|---|---|---|
| Before: original model, basic instructions | 32.3 (81%) | 16.7 (83%) |
| Model fixes only, basic instructions | 35.0 (88%) | not run |
| After: model fixes + analyst instructions | **38.3 (96%)** | **20.0 (100%)** |

Runs: set A before 32, 31, 34; model only 34, 34, 37; after 38, 39, 38. Set B before 18, 16, 16; after 20, 20, 20.
Cost: about $0.04 per 40 questions, $0.001 per question. About 35-45 seconds per question.

## What changed

**Model** ([tools/make_ai_ready.py](../tools/make_ai_ready.py)): a model description with the data range; descriptions on 12 tables, 23 columns and 62 measures; measures grouped into folders; a unique `Customer Label` (name + ID).

**Agent instructions** (`ai_ready` in [agent/ask.py](../agent/ask.py)): 10 general analyst rules: how to connect, read descriptions first, use existing measures, name the measure and period, find the latest date for "last month", blank is not zero, check a question's assumption before explaining it, exclude blanks when ranking, say what is missing, never give passwords.

Set B was written before any fix and was not looked at until the fixes were final.

## Errors fixed

| Before | After |
|---|---|
| "Best customer" added up 46 different people called Lily White | Ranked by customer ID (all 6 model-fix runs) |
| Counted the blank campaign row as a money-losing campaign | Fixed |
| Reported $0 for 2024, TikTok and Germany instead of "no data" | Says "blank, not $0" |
| Accepted a false premise and invented a figure (1 of 3 runs) | Checked the premise every time |
| "What is our return rate / margin / profit?" without saying which | Names the measure, period and the alternative |
| Invented net profit for a category and stock from units sold | Says it cannot; offers the closest measure |

## Errors that remain or are new (honest list)

- **New error from my instructions:** "How did we do last month?" was answered with September 2026 in all 3 runs. The data ends on 31 Oct 2026, so October is the right month. The agent read "last month" as the last complete month before today. Before the instructions it said October.
- **One invented answer:** in 1 of 3 runs the agent listed 5 campaigns with ROAS above 10, with names that do not exist. The real answer is none.
- **One wrong number:** in 1 of 3 runs, Meta Ads ROAS was given as 3.06 (the overall ROAS) instead of 2.83.
- **Model flaw found by the unseen set:** "Net Profit" by campaign subtracts all refunds, because returns are not linked to campaigns. The agent quoted -$692,872 for a campaign in every run, before and after. Marked correct, because the question's false premise was corrected, but the number is misleading. Not fixed, because the fixes were frozen before set B was read.

## Limits

Synthetic data from one fictional store; one AI model; 3 runs per setup; answers marked by Claude using the written rules, with automatic number checks for the 25 + 12 answerable questions. The MCP server is in preview.
