import asyncio, sys
from mcp_session import session, text
async def main():
    async with session() as s:
        for tool in sys.argv[1:]:
            print(f"##### {tool}\n" + text(await s.call_tool(tool, {"request": {"operation": "Help"}})))
asyncio.run(main())
