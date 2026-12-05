import asyncio, sys, json
from mcp_session import session
async def main():
    async with session(readonly=False) as s:
        for tool in sys.argv[1:]:
            res = await s.call_tool(tool, {"request": {"operation": "Help"}})
            h = json.loads(res.content[0].text)["help"]
            print(f"##### {tool}: {h['supportedOperations']}")
            for ex in h["examples"]:
                if ex["key"] in ("Update", "Create"):
                    v = ex["value"]
                    print(f"--- {ex['key']}: {v['description']}\nTIPS {v['tips']}\nMISTAKES {v['commonMistakes']}")
                    for r in v["exampleRequests"][:2]: print(r)
            print("NOTES", h.get("notes"))
asyncio.run(main())
