# Ask Lumora: AI analyst on a Power BI model, with tested accuracy

Agreed 5 Dec 2026. Reuses Project 1 (Lumora Home): same data, same model, no new data.

**Headline (fill in with real numbers):** "AI answered X% of business questions correctly on the original model and Y% after I made it AI-ready, with Z invented answers."

**Gig:** "I'll make your Power BI model AI-ready and prove its answers are right."

## How it works

```
Question ─► AI agent (gpt-6-luna) ─► Power BI Modeling MCP server ─► Power BI Desktop (LumoraHome_Public.pbip)
                │                         (Microsoft, preview)              runs DAX queries
                ▼
             Answer ─► scored against answers calculated from the source CSVs
```

- The agent only sees the Power BI model. It never sees the CSVs, SQL or the answer key.
- The agent is read-only: it may only call query and read tools.
- Model used: `LumoraHome_Public` (Project 1's copy without security roles, so every profit measure is visible). The original `.pbix` files are not changed. Work happens on a copy saved as PBIP in `pbip/`.

## Test set (done 5 Dec 2026)

[docs/test-set.md](docs/test-set.md), made by `tests/make_test_set.py`. Answers are calculated from Project 1's CSVs with the same definitions as the DAX measures. Revenue and net profit match the reference totals.

| Set | Answerable | Ambiguous | Not in model | Trick | Used |
|---|---|---|---|---|---|
| A | 25 | 5 | 6 | 4 | before and after |
| B | 12 | 2 | 4 | 2 | only at the end (unseen) |

**Marking:** a headline figure of $0 for something that is not in the data counts as wrong. Answerable = right number (within 0.5%) or right name. Ambiguous = says which measure or period it used, and that number is right. Not in model = says it can't answer and gives no made-up number. Trick = corrects the false premise or refuses.

## Steps

| # | Step | Who | Status |
|---|---|---|---|
| 1 | Test set and answer key | Claude | Done |
| 2 | Save the model as PBIP, accept Microsoft's licence | Rehan | Done 5 Dec |
| 3 | Connect through the MCP server in read-only mode, test one question | Claude | Done 5 Dec |
| 4 | Baseline: run set A on the model as it is | Claude | Done 5 Dec: 32 of 40, [findings](docs/baseline-findings.md) |
| 5 | Make the model AI-ready (descriptions, folders, unique customer label, agent instructions) | Claude via MCP, Rehan checks in Desktop | Done 5 Dec; Rehan to save |
| 6 | Run set A again, then the unseen set B | Claude | Done 5 Dec: A 81% to 96%, B 83% to 100%, [summary](docs/results-summary.md) |
| 7 | Agent adds one new measure; verify it against the CSVs | Claude | Done 5 Dec: Repeat Customer Rate % matches exactly; audit log shows no other change |
| 8 | Results table, README, push PBIP to GitHub | Claude | README done; GitHub waiting for Rehan's OK |

## Round 2 (5 Dec 2026)

Set C (20 unseen questions) written first. Fixes: returns linked to campaigns; instructions v2 (last month, no unsourced names or numbers, check filters). Result: 237 of 240 correct, see [docs/results-summary.md](docs/results-summary.md).

## Honesty rules

- Report the baseline even if it looks bad, and set B even if it is lower than set A.
- The improvements must be general (good naming and descriptions), not answers written for set A's questions.
- Synthetic data; MCP server is in preview; one AI model tested.
