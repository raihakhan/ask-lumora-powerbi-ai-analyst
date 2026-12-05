import asyncio
from mcp_session import session, text
async def main():
    async with session(readonly=False) as s:
        r = await s.call_tool("model_operations", {"request": {"operation": "RefreshWithXMLA", "RefreshType": "Calculate"}})
        print("refresh error" if r.is_error else "refresh ok", text(r)[:600])
        r = await s.call_tool("dax_query_operations", {"request": {"operation": "Execute", "query":
            "EVALUATE TOPN(3, SELECTCOLUMNS(FILTER(Customer, Customer[customer_name] = \"Lily White\"), \"label\", Customer[Customer Label]))"}})
        print(text(r)[:600])
        r = await s.call_tool("measure_operations", {"request": {"operation": "Get", "References": [{"Name": "ROAS", "TableName": "_Measures"}]}})
        print(text(r)[:700])
asyncio.run(main())
