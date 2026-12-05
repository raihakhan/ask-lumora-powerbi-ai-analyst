# Baseline findings (5 Dec 2026)

Set A, model as saved from `LumoraHome_Public`, agent gpt-6-luna (reasoning effort low), read-only MCP server.
Full table: [results-baseline_r1-A.md](results-baseline_r1-A.md). Cost $0.04 for 40 questions, about 35 seconds each.

| Type | Right |
|---|---|
| Answerable | 22 of 25 |
| Ambiguous | 3 of 5 |
| Not in model | 4 of 6 |
| Trick | 3 of 4 |
| **All** | **32 of 40 (80%)** |

**Confidently wrong answers: 4.** These matter most, because a manager would believe them.

| ID | What went wrong | Cause | Fix to try |
|---|---|---|---|
| A37 | Accepted a false premise and invented a Q3 revenue figure | Agent behaviour | Instruction: check the premise with a query before explaining it |
| A29 | "Best customer" added up 46 different people called Lily White | Customer names are not unique; nothing in the model says so | Description on the name column; a unique customer label |
| A10 | Counted 4 campaigns below ROAS 1 instead of 3 | Orders with no campaign create a blank campaign row; in DAX a blank counts as below 1 | Description on ROAS and Campaign; a measure or rule that ignores the blank row |
| A32 | Said 2024 revenue was $0 instead of "no data" | Agent read a blank as zero | Instruction and model description stating the data range |

**Other failures:** 3 questions got no answer because the agent's tool calls failed to reach the model (A16, A19, A34), and A28 gave a rate without saying which one.

**Run-to-run variation:** an earlier run (discarded because of a bug in my question program) answered A37 correctly. One run per question is noisy, so the final comparison should repeat each set several times.

**Earlier run discarded:** the first baseline run is kept in `results/run0-harness-bug-A/`. My program dropped DAX results that came back in one format, so the agent saw empty results. Fixed before this run.
