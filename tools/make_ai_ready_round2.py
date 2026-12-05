"""Round 2 model fixes, through the Power BI Modeling MCP server (write mode).

1. Refunds follow the campaign of the original order: Returns gets a hidden campaign_id
   (looked up from Order Lines by order_line_id) and a relationship to Campaign.
   Before this, Net Profit by campaign subtracted ALL refunds from every campaign.
2. Descriptions updated to match, plus the latest month with data.
Run with LumoraHome_Public open in Power BI Desktop, then Rehan saves (Ctrl+S).
"""
import asyncio
import json

from mcp_session import session, text
from make_ai_ready import MODEL_DESCRIPTION, TABLES, MEASURES

LATEST = " The latest month with data is October 2026, a complete month: 'last month' or 'latest month' means October 2026 unless the user gives dates."


async def call(s, tool, request, allow_error=False):
    res = await s.call_tool(tool, {"request": request})
    out = text(res)
    print(f"{'ERR' if res.is_error else 'OK '} {tool}.{request['operation']}: {out[:300]}")
    if res.is_error and not allow_error:
        raise SystemExit("Stopped: fix the error above and run again.")
    return out


async def main():
    async with session(readonly=False) as s:
        cols = json.loads(await call(s, "column_operations", {"operation": "List", "Filter": {"TableNames": ["Returns"]}}))
        if "campaign_id" not in {c["name"] for t in cols["data"] for c in t["columns"]}:
            await call(s, "column_operations", {"operation": "Create", "Definitions": [{
                "TableName": "Returns", "Name": "campaign_id", "IsHidden": True, "DataType": "Int64",
                "Expression": "LOOKUPVALUE ( 'Order Lines'[campaign_id], 'Order Lines'[order_line_id], Returns[order_line_id] )",
                "Description": "Campaign of the original order line (blank for unpaid channels). Links refunds to campaigns."}]})
            await call(s, "model_operations", {"operation": "RefreshWithXMLA", "RefreshType": "Calculate"})
        rels = await call(s, "relationship_operations", {"operation": "List"})
        if "Returns_campaign_id" not in rels and '"fromTable":"Returns","fromColumn":"campaign_id"' not in rels.replace(" ", ""):
            await call(s, "relationship_operations", {"operation": "Create", "Definitions": [{
                "FromTable": "Returns", "FromColumn": "campaign_id", "ToTable": "Campaign", "ToColumn": "campaign_id",
                "CrossFilteringBehavior": "OneDirection"}]})
            await call(s, "model_operations", {"operation": "RefreshWithXMLA", "RefreshType": "Calculate"})

        await call(s, "model_operations", {"operation": "Update", "Definition": {"Description": MODEL_DESCRIPTION + LATEST}})
        await call(s, "table_operations", {"operation": "Update", "Definitions": [
            {"Name": "Returns", "Description": TABLES["Returns"] + " Each return is linked to the campaign of its original order, so refunds by campaign are that campaign's own refunds."},
            {"Name": "Date", "Description": TABLES["Date"] + LATEST},
            {"Name": "Campaign", "Description": TABLES["Campaign"] + " Revenue, refunds and ad spend all follow the campaign, so Net Profit by campaign is that campaign's own profit after its ad spend."}]})
        folder, desc = MEASURES["Net Profit"]
        await call(s, "measure_operations", {"operation": "Update", "Definitions": [{
            "TableName": "_Measures", "Name": "Net Profit", "DisplayFolder": folder,
            "Description": desc + " By campaign, it is the campaign's own revenue minus its own costs and refunds minus its ad spend."}]})
    print("Round 2 model changes done.")


if __name__ == "__main__":
    asyncio.run(main())
