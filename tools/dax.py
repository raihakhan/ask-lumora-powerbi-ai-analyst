import asyncio, sys
from mcp_session import session, text
async def main():
    async with session() as s:
        for q in sys.argv[1:]:
            print(text(await s.call_tool("dax_query_operations", {"request": {"operation": "Execute", "query": q}}))[:1500])
asyncio.run(main())
