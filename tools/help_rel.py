import asyncio, json
from mcp_session import session
async def main():
    async with session(readonly=False) as s:
        res = await s.call_tool("relationship_operations", {"request": {"operation": "Help"}})
        h = json.loads(res.content[0].text)["help"]
        for ex in h["examples"]:
            if ex["key"] == "Create":
                print(ex["value"]["description"]); print(ex["value"]["exampleRequests"][0])
asyncio.run(main())
