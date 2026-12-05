"""Make the Lumora model AI-ready, through Microsoft's Power BI Modeling MCP server (write mode).

Changes are general (good naming, descriptions, structure), not answers to the test questions.
Run with LumoraHome_Public open in Power BI Desktop:
  ..\\.venv\\Scripts\\python make_ai_ready.py
Then Rehan checks the model in Desktop and saves (Ctrl+S) so the PBIP files update.
"""
import asyncio
import json

from mcp_session import session, text

DATA_RANGE = "Sales, returns, ad spend and sessions run from 1 May 2025 to 31 Oct 2026. The Date table runs from 1 Jan 2025 to 31 Dec 2026, so dates outside the data range return blank."

MODEL_DESCRIPTION = (
    "Lumora Home: a fictional online home-goods store selling in the US and UK (synthetic demo data). "
    + DATA_RANGE + " "
    "Answer with the measures in the _Measures table; their descriptions give the business definitions. "
    "Blank means no data, not zero. Customer names are not unique: use customer_id or Customer[Customer Label]."
)

TABLES = {
    "Order Lines": "One row per product line in an order (fact table). Order date is order_date. Revenue, costs and fees are per line. campaign_id is blank for orders that did not come from a paid campaign (Organic Search, Email, Direct).",
    "Returns": "One row per returned order line (fact table). Dated by return_date, not by the original order date, so refunds land in the month of the return.",
    "Ad Spend": "Daily ad spend, impressions and clicks by campaign, channel and country (fact table). Only the paid channels Meta Ads and Google Ads have ad spend. Not linked to products or customers.",
    "Sessions": "Daily website sessions by channel and country (fact table).",
    "Date": "Calendar table, 1 Jan 2025 to 31 Dec 2026. " + DATA_RANGE + " Use this table for every date filter.",
    "Product": "Products: 121 items. 120 are for sale in 6 categories (Kitchen & Dining, Lighting, Small Furniture, Storage, Textiles, Wall Decor); the 121st is a free gift (category Gifts, price 0).",
    "Customer": "One row per customer (30,748). customer_name is NOT unique (about 900 names are shared by many people). Group or rank customers by customer_id or Customer Label, never by name alone.",
    "Channel": "Marketing channels: Meta Ads and Google Ads (Paid); Organic Search, Email and Direct (Unpaid). There are no other channels.",
    "Country": "Countries the store sells in: United States (US) and United Kingdom (UK) only.",
    "Campaign": "15 paid ad campaigns (Meta Ads and Google Ads). Orders with no campaign create a blank campaign row when you group by campaign; exclude it when ranking or counting campaigns.",
    "Profit Steps": "Helper table for the profit waterfall chart. Not business data; do not use it to answer questions.",
    "Profit Access": "Helper table for row-level security. Not business data.",
}

COLUMNS = {
    ("Customer", "customer_name"): "Customer's name. NOT unique: many different customers share the same name. Do not group or rank by this column; use customer_id or Customer Label.",
    ("Customer", "customer_id"): "Unique customer ID. Use this to identify or rank customers.",
    ("Customer", "first_order_date"): "Date of the customer's first order.",
    ("Customer", "cohort_month"): "Month of the first order (YYYY-MM), used for cohort retention.",
    ("Customer", "first_channel_name"): "Channel of the customer's first order.",
    ("Order Lines", "order_date"): "Date the order was placed.",
    ("Order Lines", "campaign_id"): "Paid campaign that brought the order. Blank for unpaid channels (Organic Search, Email, Direct).",
    ("Order Lines", "is_first_order"): "1 if this line belongs to the customer's first order, else 0.",
    ("Order Lines", "months_since_first_order"): "Months between this order and the customer's first order (0 = first month). For cohort analysis.",
    ("Order Lines", "unit_price"): "Price per unit before discount.",
    ("Order Lines", "discount_amount"): "Discount on the whole line, in dollars.",
    ("Order Lines", "unit_cost"): "Product cost per unit.",
    ("Returns", "return_date"): "Date of the return. Refunds are counted on this date.",
    ("Returns", "return_reason"): "Reason given for the return.",
    ("Returns", "is_restocked"): "1 if the item went back into stock (its cost is recovered), else 0.",
    ("Campaign", "campaign_name"): "Campaign name, unique. Format: Channel | Type | Audience.",
    ("Campaign", "objective"): "Prospecting, Retargeting, Brand and similar campaign goals.",
    ("Date", "year_month"): "Year and month as text, for example 2026-10.",
    ("Date", "Year_"): "Month label, for example Jan 2026 (sorted by year_month).",
    ("Date", "quarter"): "Calendar quarter number 1 to 4.",
    ("Date", "is_weekend"): "1 for Saturday and Sunday.",
    ("Product", "category"): "Product category: 6 sales categories plus Gifts (one free gift item).",
    ("Product", "standard_cost"): "Standard cost per unit, used to value restocked returns.",
}

NEW_COLUMNS = [{
    "Name": "Customer Label", "TableName": "Customer",
    "Expression": "Customer[customer_name] & \" (#\" & Customer[customer_id] & \")\"",
    "Description": "Unique customer label: name plus ID, for example 'Lily White (#123)'. Use this to group or rank customers.",
}]

# Measure: (display folder, description). Business definitions from Project 1 docs/measures.md.
MEASURES = {
    "Gross Sales": ("1 Sales", "Quantity x unit price, before discounts."),
    "Discounts": ("1 Sales", "Total discounts given, in dollars."),
    "Revenue": ("1 Sales", "Sales after discounts and before refunds (Gross Sales - Discounts). Dated by order date. The main 'sales' or 'revenue' figure."),
    "Orders": ("1 Sales", "Number of distinct orders."),
    "Units Sold": ("1 Sales", "Number of units sold."),
    "Average Order Value": ("1 Sales", "Revenue / Orders (AOV)."),
    "Discount %": ("1 Sales", "Discounts / Gross Sales."),
    "Product Cost": ("2 Profit", "Quantity x unit cost of items sold."),
    "Gross Profit": ("2 Profit", "Revenue - Product Cost. Works by product and customer."),
    "Gross Margin %": ("2 Profit", "Gross Profit / Revenue."),
    "Refunds": ("2 Profit", "Money refunded for returns, counted on the return date."),
    "Recovered Cost": ("2 Profit", "Cost recovered when a returned item goes back into stock."),
    "Shipping Cost": ("2 Profit", "Shipping paid by the store."),
    "Payment Fees": ("2 Profit", "Card and payment processing fees."),
    "Contribution Profit": ("2 Profit", "Profit before advertising: Gross Profit - Refunds + Recovered Cost - Shipping - Payment Fees. Use this for profit by product, category or customer."),
    "Contribution Margin %": ("2 Profit", "Contribution Profit / Revenue."),
    "Ad Spend": ("2 Profit", "Advertising spend (Meta Ads and Google Ads only). Not linked to products or customers."),
    "Net Profit": ("2 Profit", "Final profit after advertising: Contribution Profit - Ad Spend. Blank by design when filtered by product, category or customer, because ad spend cannot be split that way; then say it cannot be calculated and offer Contribution Profit. When someone asks for 'profit' without saying which, give Net Profit and say so."),
    "Net Margin %": ("2 Profit", "Net Profit / Revenue."),
    "Impressions": ("3 Marketing", "Ad impressions."),
    "Clicks": ("3 Marketing", "Ad clicks."),
    "CTR": ("3 Marketing", "Click-through rate: Clicks / Impressions."),
    "CPC": ("3 Marketing", "Cost per click: Ad Spend / Clicks."),
    "Paid Revenue": ("3 Marketing", "Revenue from orders that came through a paid campaign."),
    "Paid Orders": ("3 Marketing", "Orders that came through a paid campaign."),
    "ROAS": ("3 Marketing", "Return on ad spend: Paid Revenue / Ad Spend. Below 1 means the campaign loses money on ads. Blank where there is no ad spend (unpaid channels, the blank campaign row); blank is not below 1, so exclude blanks when ranking or counting."),
    "CPA": ("3 Marketing", "Cost per acquisition: Ad Spend / Paid Orders."),
    "Blended ROAS": ("3 Marketing", "All revenue / all ad spend."),
    "Sessions": ("3 Marketing", "Website sessions."),
    "Conversion Rate": ("3 Marketing", "Orders / Sessions."),
    "Returned Units": ("4 Returns", "Units returned, counted on the return date."),
    "Return Rate %": ("4 Returns", "Returned Units / Units Sold. The standard 'return rate'."),
    "Refund Rate %": ("4 Returns", "Refunds / Revenue: returns measured in money."),
    "Customers": ("5 Customers", "Distinct customers who ordered in the period."),
    "New Customers": ("5 Customers", "Customers whose first order is in the period."),
    "Returning Customers": ("5 Customers", "Customers - New Customers."),
    "Returning Customer %": ("5 Customers", "Returning Customers / Customers."),
    "New Customer Revenue": ("5 Customers", "Revenue from first orders."),
    "Returning Customer Revenue": ("5 Customers", "Revenue from repeat orders."),
    "Paid New Customers": ("5 Customers", "New customers whose first order came from a paid campaign."),
    "CAC": ("5 Customers", "Customer acquisition cost: Ad Spend / Paid New Customers."),
    "Customer Lifetime Value": ("5 Customers", "Average revenue per customer over all dates (ignores date filters)."),
    "Cohort Size": ("5 Customers", "Customers in a first-order cohort. For the cohort matrix (Customer[cohort_month] x Order Lines[months_since_first_order])."),
    "Cohort Active Customers": ("5 Customers", "Cohort customers who ordered in a given month since their first order."),
    "Cohort Retention %": ("5 Customers", "Cohort Active Customers / Cohort Size."),
    "Revenue PP": ("6 Time comparison", "Revenue in the previous period of the same length."),
    "Revenue vs PP %": ("6 Time comparison", "Change in revenue vs the previous period."),
    "Net Profit PP": ("6 Time comparison", "Net Profit in the previous period of the same length."),
    "Net Profit vs PP %": ("6 Time comparison", "Change in Net Profit vs the previous period."),
    "Orders PP": ("6 Time comparison", "Orders in the previous period of the same length."),
    "Orders vs PP %": ("6 Time comparison", "Change in orders vs the previous period."),
    "AOV PP": ("6 Time comparison", "Average order value in the previous period."),
    "AOV vs PP %": ("6 Time comparison", "Change in AOV vs the previous period."),
    "Ad Spend PP": ("6 Time comparison", "Ad spend in the previous period of the same length."),
    "Ad Spend vs PP %": ("6 Time comparison", "Change in ad spend vs the previous period."),
    "Revenue PY": ("6 Time comparison", "Revenue for the same dates one year earlier. Blank before May 2026 because data starts in May 2025."),
    "Revenue YoY %": ("6 Time comparison", "Revenue change vs the same dates last year."),
    "Net Profit PY": ("6 Time comparison", "Net Profit for the same dates one year earlier."),
    "Net Profit YoY %": ("6 Time comparison", "Net Profit change vs the same dates last year."),
    "Revenue YTD": ("6 Time comparison", "Revenue from 1 January to the last date in the filter."),
    "Profit Walk": ("9 Report helpers", "Helper for the waterfall chart. Not for answering questions."),
    "Can See Profit": ("9 Report helpers", "Security helper. Not for answering questions."),
}


async def call(s, tool, request):
    res = await s.call_tool(tool, {"request": request})
    out = text(res)
    ok = not res.is_error
    print(f"{'OK ' if ok else 'ERR'} {tool}.{request['operation']}: {out[:300]}")
    if not ok:
        raise SystemExit("Stopped: fix the error above and run again.")
    return out


async def main():
    async with session(readonly=False) as s:
        await call(s, "model_operations", {"operation": "Update", "Definition": {"Description": MODEL_DESCRIPTION}})
        await call(s, "table_operations", {"operation": "Update", "Definitions": [
            {"Name": t, "Description": d} for t, d in TABLES.items()]})
        await call(s, "column_operations", {"operation": "Update", "Definitions": [
            {"TableName": t, "Name": c, "Description": d} for (t, c), d in COLUMNS.items()]})
        existing = json.loads(await call(s, "column_operations", {"operation": "List", "Filter": {"TableNames": ["Customer"]}}))
        names = {c["name"] for t in existing["data"] for c in t["columns"]}
        if "Customer Label" not in names:
            await call(s, "column_operations", {"operation": "Create", "Definitions": NEW_COLUMNS})
        await call(s, "measure_operations", {"operation": "Update", "Definitions": [
            {"TableName": "_Measures", "Name": m, "DisplayFolder": f, "Description": d}
            for m, (f, d) in MEASURES.items()]})
    print("Done. Check in Power BI Desktop, then save.")


if __name__ == "__main__":
    asyncio.run(main())
