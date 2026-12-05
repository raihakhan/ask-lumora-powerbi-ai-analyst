# Ask Lumora: an AI analyst on a Power BI model, with tested accuracy

An AI agent answers business questions by querying a Power BI semantic model through Microsoft's Power BI Modeling MCP server. I tested it on 60 questions with known answers, made the model "AI-ready", and tested it again.

**Result (3 runs each):** correct answers rose from **81% to 96%** on the 40 test questions, and from **83% to 100%** on 20 unseen questions written before any fix.

Synthetic data for a fictional online store (Lumora Home, from my [Power BI e-commerce dashboard](../project-1-ecommerce-ads-dashboard/README.md)).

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

| Setup | 40 test questions | 20 unseen questions |
|---|---|---|
| Original model, basic instructions | 81% | 83% |
| Model fixes only | 88% | not run |
| Model fixes + analyst instructions | **96%** | **100%** |

Each question costs about $0.001 and takes 35 to 45 seconds. Details, errors fixed and errors that remain: [docs/results-summary.md](docs/results-summary.md).

**Errors the fixes removed:** merging 46 different customers who share a name; counting a blank campaign row as a losing campaign; reporting "$0" for data that does not exist; inventing a figure to explain a false premise; vague answers that did not say which measure was used.

**Still not perfect:** a new error caused by the instructions ("last month" read as September), one invented answer in 3 runs, and a model flaw found by the unseen questions (net profit by campaign). All listed in the results summary.

## What "AI-ready" meant here

1. **Model** ([tools/make_ai_ready.py](tools/make_ai_ready.py)), applied through the MCP server:
   - a model description with the date range and the main rules;
   - descriptions on 12 tables, 23 columns and all 62 measures, including when a measure is blank by design;
   - measures grouped into display folders;
   - a unique `Customer Label` (name + ID), because customer names repeat.
2. **Agent instructions** (`ai_ready` in [agent/ask.py](agent/ask.py)): 10 general analyst rules, for example "name the measure and period", "blank is not zero", "check a question's assumption before explaining it".

**Agent building:** the agent also added a new measure (`Repeat Customer Rate %`) in write mode. Its value matched the source data exactly (29.64% overall, 29.82% US, 29.32% UK), and Microsoft's audit log shows it made no other change.

## Files

| Path | What |
|---|---|
| `pbip/` | The Power BI project (PBIP, TMDL), after the AI-ready changes |
| `agent/ask.py` | The agent: MCP client + OpenAI Responses API |
| `tools/make_ai_ready.py` | The model changes |
| `tests/` | Test set generator, answer keys, scoring |
| `results/<setup>_r<run>-<set>/` | Every answer (`answers.json`) and its mark (`marks.json`) |
| `docs/` | Test set, baseline findings, results per run, summary |

## Run it

Needs Power BI Desktop with `pbip/LumoraHome_Public.pbip` open, Node.js, and an OpenAI key in `../.env.txt` (`openai_api=`). Accept Microsoft's MCP server licence first (see [docs/step-2-guide.md](docs/step-2-guide.md)).

```
py -3.10 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python agent\ask.py --q "What was revenue in October 2026?" --prompt ai_ready
.venv\Scripts\python agent\ask.py --set A --run ai_ready_r1 --prompt ai_ready
.venv\Scripts\python tests\score.py ai_ready_r1 A
```

## Limits

Synthetic data from one fictional store; one AI model; 3 runs per setup; non-numeric answers marked by Claude using written rules (numbers are checked automatically). Microsoft's MCP server is in public preview.
