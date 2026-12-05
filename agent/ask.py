"""Ask Lumora: an AI agent that answers business questions from the Power BI model.

The agent talks to Power BI Desktop through Microsoft's Power BI Modeling MCP server,
writes DAX queries, and answers. It never sees the CSV files, SQL or the answer key.

Usage (from the project-5 folder, with the PBIP model open in Power BI Desktop):
  .venv\\Scripts\\python agent\\ask.py --list-tools            # show the MCP server's tools
  .venv\\Scripts\\python agent\\ask.py --q "What was revenue in October 2026?"
  .venv\\Scripts\\python agent\\ask.py --set A --run baseline  # all questions in tests/questions_A.json
"""
import argparse
import asyncio
import json
import os
import time
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
MODEL = "gpt-6-luna"
PRICE_IN, PRICE_CACHED, PRICE_OUT = 0.10, 0.01, 0.50  # $ per million tokens, from Project 4, checked 2 Dec 2026
EFFORT = "low"  # reasoning effort, kept the same for every run
MAX_ROUNDS = 15
MAX_TOOL_TEXT = 8000
MCP_PACKAGE = "@microsoft/powerbi-modeling-mcp@1.0.1"
PBI_FILE = "LumoraHome_Public"  # PBIP copy of Project 1's public file (no security roles), open in Power BI Desktop

# Read-only is enforced by the server itself (--readonly). These tools are offered to the agent:
ALLOWED_TOOLS = {"connection_operations", "database_operations", "model_operations", "table_operations",
                 "column_operations", "measure_operations", "relationship_operations", "dax_query_operations"}
NPM_CACHE = ROOT.parent / ".npm-cache"   # keep npx downloads on D:

SYSTEM_PROMPTS = {
    # Baseline: what a typical first setup looks like. Kept fixed for the before/after comparison.
    "baseline": (
        "You are a data analyst for an online store. Answer the user's business question using the "
        "Power BI semantic model you are connected to. Run DAX queries to get the numbers. "
        "Give a short answer with the number."
    ),
}
# Same opening as baseline, plus general analyst rules. Not tied to any test question.
SYSTEM_PROMPTS["builder"] = None  # set below
SYSTEM_PROMPTS["ai_ready"] = SYSTEM_PROMPTS["baseline"] + """

How to work:
1. Connecting: put every tool argument inside a "request" object, for example
   {"request": {"operation": "ListLocalInstances"}}. If no connection exists, call connection_operations
   ListLocalInstances, then Connect with "connectionString": "Data Source=localhost:<port>".
2. Before querying, read the model: model_operations Get (model description), and the descriptions of the
   tables and measures you plan to use. Follow what the descriptions say.
3. Use the existing measures in the _Measures table. Do not rebuild a measure from raw columns.
4. In every answer, name the measure and the period you used (for example "Net Profit, all dates").
   If the question is vague ("profit", "return rate", "best"), pick the standard measure, say which one,
   and mention the main alternative.
5. Relative dates ("last month", "this year"): first query the latest date that has data, then say which
   dates you used.
6. Blank is not zero. If a period, country, channel or item has no data or does not exist in the model,
   say so plainly. Never report $0 for something that is not in the data.
7. If the question assumes something ("why did X rise", "confirm that Y is best"), check it with a query
   first. If the assumption is false, say so and give the real figures.
8. When ranking or counting items by a measure, exclude items where the measure is blank.
9. If the model cannot answer, say what is missing and offer the closest thing it can answer.
10. Never give passwords, keys or personal contact details.
"""
# Round 2: rule 5 rewritten (round 1 version made the agent pick September), rules 11-12 added.
SYSTEM_PROMPTS["ai_ready_v2"] = SYSTEM_PROMPTS["ai_ready"].replace(
    """5. Relative dates ("last month", "this year"): first query the latest date that has data, then say which
   dates you used.""",
    """5. Relative dates ("last month", "latest month", "this year"): the data does not run up to today. First
   query the latest date that has data. "Last month" and "latest month" mean the calendar month of that
   latest date (do not skip it because today is later). "This year" means 1 January to that latest date.
   Say which dates you used.""").replace(
    """10. Never give passwords, keys or personal contact details.""",
    """10. Never give passwords, keys or personal contact details.
11. Every name and number in your answer must come from a query result you received in this conversation.
    If a query fails or returns no rows, say so; never fill the gap with names or numbers of your own.
12. Before answering, check that your query used every filter in the question (country, channel,
    campaign, product, category, period). If one is missing, run the query again with it.""")
assert SYSTEM_PROMPTS["ai_ready_v2"].count("\n11.") == 1 and "calendar month of that" in SYSTEM_PROMPTS["ai_ready_v2"]
SYSTEM_PROMPTS["builder"] =SYSTEM_PROMPTS["ai_ready"] + """
You may now add new measures to the _Measures table with measure_operations Create, each with a
Description and a DisplayFolder that matches the existing folders. Do not change, rename or delete
anything that already exists. After creating a measure, test it with a DAX query and report the result.
"""


def openai_key():
    """Read openai_api= from the main folder's .env.txt; never print it."""
    for line in (ROOT.parent / ".env.txt").read_text(encoding="utf-8").splitlines():
        if line.strip().lower().startswith("openai_api="):
            return line.split("=", 1)[1].strip()
    raise RuntimeError("No openai_api= line in .env.txt")


def tool_text(result):
    parts = []
    for c in result.content:
        if getattr(c, "text", None):
            parts.append(c.text)
        elif getattr(c, "resource", None) is not None:  # DAX results come back as an embedded resource
            parts.append(getattr(c.resource, "text", None) or f"[binary resource {getattr(c.resource, 'uri', '')}]")
    text = "\n".join(p for p in parts if p)
    return text[:MAX_TOOL_TEXT] + ("\n...[cut]" if len(text) > MAX_TOOL_TEXT else "")


async def ask_one(session, client, tools, system, question, history=None):
    """history: earlier turns of a chat, [{"role": "user"|"assistant", "content": text}, ...] (chat page only)."""
    items = [{"role": h["role"], "content": h["content"]} for h in (history or [])]
    items.append({"role": "user", "content": question})
    calls, usage = [], {"in": 0, "cached": 0, "out": 0}
    for _ in range(MAX_ROUNDS):
        r = client.responses.create(model=MODEL, instructions=system, input=items, tools=tools,
                                    reasoning={"effort": EFFORT})
        u = r.usage
        usage["in"] += u.input_tokens
        usage["out"] += u.output_tokens
        det = getattr(u, "input_tokens_details", None)
        usage["cached"] += getattr(det, "cached_tokens", 0) or 0
        items += [o.model_dump(exclude_none=True) for o in r.output]
        fcalls = [o for o in r.output if o.type == "function_call"]
        if not fcalls:
            return r.output_text, calls, usage
        for tc in fcalls:
            name = tc.name
            args = json.loads(tc.arguments or "{}")
            if name not in ALLOWED_TOOLS:
                out = f"Tool '{name}' is not allowed (read-only agent)."
            else:
                try:
                    out = tool_text(await session.call_tool(name, args))
                except Exception as e:  # tool errors go back to the agent
                    out = f"Tool error: {e}"
            calls.append({"tool": name, "args": args, "result": out[:2000]})
            items.append({"type": "function_call_output", "call_id": tc.call_id, "output": out})
    return "[stopped: too many steps]", calls, usage


def cost(u):
    return ((u["in"] - u["cached"]) * PRICE_IN + u["cached"] * PRICE_CACHED + u["out"] * PRICE_OUT) / 1e6


async def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # answers can contain characters such as the minus sign
    ap = argparse.ArgumentParser()
    ap.add_argument("--list-tools", action="store_true")
    ap.add_argument("--q")
    ap.add_argument("--set", choices=["A", "B", "C"])
    ap.add_argument("--prompt", default="baseline", help="which system prompt to use")
    ap.add_argument("--run", default="baseline", help="results folder label")
    ap.add_argument("--write", action="store_true", help="allow model changes (step 7 only)")
    ap.add_argument("--chat", action="store_true", help="type questions one by one")
    a = ap.parse_args()

    env = dict(os.environ)
    if "PBI_MODELING_MCP_ACCEPT_EULA" not in env:  # set by Rehan at Windows user level (step 2)
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            env["PBI_MODELING_MCP_ACCEPT_EULA"] = winreg.QueryValueEx(k, "PBI_MODELING_MCP_ACCEPT_EULA")[0]
    env["npm_config_cache"] = str(NPM_CACHE)
    log_dir = ROOT / "results" / "mcp-audit"
    log_dir.mkdir(parents=True, exist_ok=True)
    server = StdioServerParameters(command="npx.cmd", args=[
        "-y", MCP_PACKAGE, "--readwrite" if a.write else "--readonly", f"--audit-log-path={log_dir}"], env=env)
    errlog = open(log_dir / "server.log", "a", encoding="utf-8") if a.chat else sys.stderr  # keep chat screen clean
    async with stdio_client(server, errlog=errlog) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            listed = (await session.list_tools()).tools
            if a.list_tools:
                for t in listed:
                    print(f"- {t.name}: {(t.description or '').splitlines()[0][:150]}")
                return
            tools = [{"type": "function", "name": t.name, "description": t.description or "",
                      "parameters": t.input_schema, "strict": False}
                     for t in listed if t.name in ALLOWED_TOOLS]
            client = OpenAI(api_key=openai_key())
            system = SYSTEM_PROMPTS[a.prompt] + f"\nThe model is the file '{PBI_FILE}' open in Power BI Desktop."

            if a.chat:
                print("\nAsk Lumora is ready. Type a business question and press Enter (empty line to quit).\n")
                while True:
                    try:
                        question = input("You: ").strip()
                    except EOFError:
                        break
                    if not question:
                        break
                    print("   (thinking... about 30-45 seconds)")
                    t0 = time.time()
                    answer, calls, usage = await ask_one(session, client, tools, system, question)
                    print(f"\nAsk Lumora: {answer}\n   [{len(calls)} model queries, {time.time() - t0:.0f}s, ${cost(usage):.4f}]\n")
                return

            questions = ([{"id": "Q", "question": a.q}] if a.q else
                         json.loads((ROOT / "tests" / f"questions_{a.set}.json").read_text(encoding="utf-8")))
            out_dir = ROOT / "results" / f"{a.run}-{a.set or 'single'}"
            out_dir.mkdir(parents=True, exist_ok=True)
            rows = []
            for q in questions:
                t0 = time.time()
                answer, calls, usage = await ask_one(session, client, tools, system, q["question"])
                row = {"id": q["id"], "question": q["question"], "answer": answer,
                       "tool_calls": len(calls), "seconds": round(time.time() - t0, 1),
                       "cost_usd": round(cost(usage), 5), "usage": usage}
                rows.append(row)
                (out_dir / f"{q['id']}.json").write_text(
                    json.dumps({**row, "calls": calls}, indent=2), encoding="utf-8")
                print(f"{q['id']}  {row['seconds']:>5}s  ${row['cost_usd']:.4f}  {answer[:110]!r}")
            (out_dir / "answers.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
            print(f"\nTotal cost ${sum(r['cost_usd'] for r in rows):.4f} for {len(rows)} questions")


if __name__ == "__main__":
    asyncio.run(main())
