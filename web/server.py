"""Ask Lumora chat page: a web chat next to the dashboard, answering from the live Power BI model.

Start (with pbip/LumoraHome_Public.pbip open in Power BI Desktop):
  .venv\\Scripts\\python -m uvicorn web.server:app --port 8010
Then open http://localhost:8010

One MCP session (read-only) is opened at start-up and shared; questions are answered one at a time.
"""
import asyncio
import json
import sys
import time
from contextlib import AsyncExitStack, asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "agent"))
sys.path.insert(0, str(ROOT / "tools"))
import ask  # noqa: E402
from mcp_session import session as mcp_session  # noqa: E402

PROMPT = "ai_ready_v2"
LOG = ROOT / "results" / "web-chat-log.jsonl"
STATE = {}


@asynccontextmanager
async def lifespan(app):
    async with AsyncExitStack() as stack:
        s = await stack.enter_async_context(mcp_session(readonly=True))
        listed = (await s.list_tools()).tools
        STATE.update(
            session=s,
            client=OpenAI(api_key=ask.openai_key()),
            tools=[{"type": "function", "name": t.name, "description": t.description or "",
                    "parameters": t.input_schema, "strict": False}
                   for t in listed if t.name in ask.ALLOWED_TOOLS],
            system=ask.SYSTEM_PROMPTS[PROMPT] + f"\nThe model is the file '{ask.PBI_FILE}' open in Power BI Desktop."
                   " You are already connected to it.",
            lock=asyncio.Lock(),
        )
        print("Ask Lumora is ready: http://localhost:8010")
        yield


app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=ROOT / "web" / "static"), name="static")


MAX_TURNS = 6  # earlier question-and-answer pairs sent with each new question
CHAT_RULE = ("\n13. This is a chat. Earlier messages are context: when the user says 'the above', 'same period', "
             "'that', 'only in the UK' and similar, carry over the dates, filters and measure from the earlier "
             "question, and say which ones you carried over. Still query the model for every new number.")


class Turn(BaseModel):
    role: str
    content: str


class Question(BaseModel):
    question: str
    history: list[Turn] = []


@app.get("/")
def index():
    return FileResponse(ROOT / "web" / "static" / "index.html")


@app.post("/api/ask")
async def api_ask(q: Question):
    text = q.question.strip()
    if not text or len(text) > 500:
        raise HTTPException(400, "Please ask a question of up to 500 characters.")
    history = [{"role": t.role, "content": t.content[:4000]} for t in q.history
               if t.role in ("user", "assistant")][-2 * MAX_TURNS:]
    async with STATE["lock"]:
        t0 = time.time()
        answer, calls, usage = await ask.ask_one(STATE["session"], STATE["client"], STATE["tools"],
                                                 STATE["system"] + CHAT_RULE, text, history)
    row = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "question": text, "history_turns": len(history) // 2, "answer": answer,
           "queries": len(calls), "seconds": round(time.time() - t0, 1), "cost_usd": round(ask.cost(usage), 5)}
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    return {k: row[k] for k in ("answer", "queries", "seconds", "cost_usd")}
