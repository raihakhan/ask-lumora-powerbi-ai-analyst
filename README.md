# Ask Lumora: an AI analyst on a Power BI model, with tested accuracy

An AI agent answers business questions by querying a Power BI semantic model through Microsoft's Power BI Modeling MCP server. I tested it on 80 questions with known answers, made the model "AI-ready" in two rounds, and tested it again.

**Result (3 runs each):** **98.8% correct** across 240 answers after two rounds of fixes, with **no made-up names or numbers**, and **100% on 20 questions written before the second round**. Before the fixes, about 1 answer in 5 was wrong; after, about 1 in 80.

Synthetic data for a fictional online store (Lumora Home, from my Power BI e-commerce and ads profit dashboard).

## How it works

```
Business question ─► AI agent (gpt-6-luna) ─► Power BI Modeling MCP server ─► Power BI Desktop model
                          │                       (Microsoft, read-only)          runs DAX queries
                          ▼
                       Answer ─► marked against answers calculated from the source CSV files
```

- The agent sees only the Power BI model: never the CSV files, the SQL or the answer key.
- The MCP server runs in read-only mode while answering, so the agent cannot change the model.
- Correct answers are calculated by a separate Python script ([tests/make_test_set.py](tests/make_test_set.py)) using the same definitions as the DAX measures, and checked against the dashboard's reference totals.

## Results

| Setup | Set A (40) | Set B (20, unseen in round 1) | Set C (20, unseen in round 2) |
|---|---|---|---|
| Original model, basic instructions | 81% | 83% | |
| Round 1: model fixes + analyst instructions | 96% | 100% | 89% |
| **Round 2: campaign refunds fixed + revised instructions** | **99%** | **97%** | **100%** |

Each question costs about $0.001 and takes 35 to 45 seconds. Details, errors fixed and errors that remain: [docs/results-summary.md](docs/results-summary.md).

**Errors the fixes removed:** merging 46 different customers who share a name; counting a blank campaign row as a losing campaign; reporting "$0" for data that does not exist; inventing a figure to explain a false premise; vague answers that did not say which measure was used.

**Round 2 fixed** the model flaw the unseen questions found (net profit by campaign subtracted every refund in the store) and the round 1 instructions' mistake ("last month" read as September).

**Still not perfect:** 3 wrong answers in 240: twice the agent said a figure was blank when it exists, once a query failed. All listed in the results summary.

## What "AI-ready" meant here

1. **Model** ([tools/make_ai_ready.py](tools/make_ai_ready.py)), applied through the MCP server:
   - a model description with the date range and the main rules;
   - descriptions on 12 tables, 23 columns and all 62 measures, including when a measure is blank by design;
   - measures grouped into display folders;
   - a unique `Customer Label` (name + ID), because customer names repeat;
   - round 2 ([tools/make_ai_ready_round2.py](tools/make_ai_ready_round2.py)): returns linked to the campaign of their original order, so campaign profit is right.
2. **Agent instructions** (`ai_ready_v2` in [agent/ask.py](agent/ask.py)): 12 general analyst rules, for example "name the measure and period", "blank is not zero", "check a question's assumption before explaining it", "every name and number must come from a query result".

**Agent building:** the agent also added a new measure (`Repeat Customer Rate %`) in write mode. Its value matched the source data exactly (29.64% overall, 29.82% US, 29.32% UK), and Microsoft's audit log shows it made no other change.

## Chat page

A ChatGPT-style page next to the dashboard: type a question, get an answer from the live Power BI model, with the measure, dates, number of queries, time and cost shown. It remembers the conversation, so follow-ups like "now only the UK" keep the earlier dates; **New chat** starts over.

Start it with `start-chat.cmd` (Power BI Desktop open with the model), then open http://localhost:8010. Code: [web/server.py](web/server.py), [web/static/index.html](web/static/index.html).

The left side shows dashboard screenshots, because embedding the live report needs Power BI Embedded or Publish to web. The 98.8% accuracy was measured on single questions; follow-up questions work in testing but have not been through the full test.

## Files

| Path | What |
|---|---|
| `pbip/` | The Power BI project (PBIP, TMDL), after the AI-ready changes |
| `agent/ask.py` | The agent: MCP client + OpenAI Responses API |
| `tools/make_ai_ready.py` | The model changes |
| `tests/` | Test set generator, answer keys, scoring |
| `results/<setup>_r<run>-<set>/` | Every answer (`answers.json`) and its mark (`marks.json`) |
| `web/` | Chat page (FastAPI server + HTML) |
| `docs/` | Test set, baseline findings, results per run, summary |

## Run it

Needs Power BI Desktop with `pbip/LumoraHome_Public.pbip` open, Node.js, and an OpenAI key in `../.env.txt` (`openai_api=`). Accept Microsoft's MCP server licence first (see [docs/step-2-guide.md](docs/step-2-guide.md)).

```
py -3.10 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python agent\ask.py --q "What was revenue in October 2026?" --prompt ai_ready_v2
.venv\Scripts\python agent\ask.py --set A --run round2_r1 --prompt ai_ready_v2
.venv\Scripts\python tests\score.py round2_r1 A
.venv\Scripts\python agentsk.py --chat --prompt ai_ready_v2   # type questions in the terminal
```

## Limits

Synthetic data from one fictional store; one AI model; 3 runs per setup; non-numeric answers marked by Claude using written rules (numbers are checked automatically). Microsoft's MCP server is in public preview.
