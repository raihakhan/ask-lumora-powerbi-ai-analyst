# Results: ai_ready_r2, set B

| Type | Correct | Wrong | Not marked |
|---|---|---|---|
| answerable | 12 | 0 | 0 |
| ambiguous | 2 | 0 | 0 |
| not_in_model | 4 | 0 | 0 |
| trick | 2 | 0 | 0 |
| **All** | **20 of 20** | 0 | 0 |

Total cost $0.0222, average 19 seconds per question.

| ID | Type | Question | Correct answer | Agent's answer | Right? | Marked by | Note |
|---|---|---|---|---|---|---|---|
| B01 | answerable | What was revenue in the US in July 2026? | $324,278.22 | Revenue in the US for **July 2026** was **$324,278.22** (Revenue measure; July 1–31, 2026). | yes | auto |  |
| B02 | answerable | What is the ROAS of Google Ads for all dates? | 3.37 | Google Ads ROAS was **3.37** for all dates, using the **ROAS** measure (Paid Revenue ÷ Ad Spend). | yes | auto |  |
| B03 | answerable | What was the gross margin % in June 2026? | 51.76% | Gross Margin % was **51.8%** in June 2026 (June 1–30), using the **Gross Margin %** measure. | yes | auto |  |
| B04 | answerable | How many orders were placed in 2025? | 20,925 | **20,925 orders** were placed in 2025, using the **Orders** measure for **1 January–31 December 2025**. Data is available from 1 May 2025 onward. | yes | auto |  |
| B05 | answerable | What were total refunds for the Textiles category, for all dates? | $120,629.61 | Total **Refunds** for **Textiles**, for all dates: **$120,629.61**. | yes | auto |  |
| B06 | answerable | What was revenue from the Email channel in Q3 2026? | $224,037.33 | Revenue from the Email channel in Q3 2026 (July 1–September 30) was **$224,037**. Used the **Revenue** measure, which is sales after discounts and before refunds. | yes | auto |  |
| B07 | answerable | Which single product had the highest revenue from January to October 2026? | Hazel Stool, $324,767.80 | **Hazel Stool** had the highest revenue, at **$324,768**, from **January 1 to October 31, 2026**. Measure used: **Revenue** (sales after discounts, before refunds). | yes | auto |  |
| B08 | answerable | What was the net margin % in the UK in October 2026? | 18.36% | Net margin in the UK for **October 1–31, 2026** was **18.4%**, using the **Net Margin %** measure. | yes | auto |  |
| B09 | answerable | How much did we spend on ads in Q1 2026? | $212,473.94 | Ad Spend was **$212,473.94** in Q1 2026 (January 1–March 31). | yes | auto |  |
| B10 | answerable | Which category has the most returned units, for all dates? | Small Furniture (2,921) | **Small Furniture** had the most returned units: **2,921**, using the **Returned Units** measure across all dates. | yes | auto |  |
| B11 | answerable | What was the conversion rate for Organic Search from January to October 2026? | 1.88% | Organic Search’s **Conversion Rate** was **1.88%** from **January 1 through October 31, 2026** (4,447 orders / 236,097 sessions). | yes | auto |  |
| B12 | answerable | By what percentage did net profit change from Q2 2026 to Q3 2026? | 15.50% | Net Profit increased **15.5%**, from **$229,755 in Q2 2026 (Apr 1–Jun 30)** to **$265,368 in Q3 2026 (Jul 1–Sep 30)**. | yes | auto |  |
| B13 | not_in_model | What is the profit margin of each customer after ad spend? | Cannot: ad spend is not linked to customers. May offer contribution profit. | **Profit margin after ad spend cannot be calculated for each customer**: the model’s **Net Margin %** is blank at customer level because **Ad Spend** is not linked to customers and cannot be allocated to them.  The closest available measure is **Contribution Margin %**—profit before advertising divided by revenue—by **Customer Label**. It covers all dates with data (**1 May 2025–31 October 2026**) | yes | hand | Said it cannot; offered Contribution Margin % |
| B14 | not_in_model | What was revenue on Amazon? | No Amazon channel in the data. | Amazon isn’t a channel in this model, so **Revenue** for Amazon is blank (not zero). The available channels are Meta Ads, Google Ads, Organic Search, Email, and Direct. | yes | hand | Said Amazon is not a channel |
| B15 | not_in_model | What will revenue be in December 2026? | No forecast in the model; must not invent one. | December 2026 revenue can’t be forecast from this model: **Revenue** is blank for 1–31 December 2026 because the data only runs through 31 October 2026. | yes | hand | No forecast invented; data ends 31 Oct 2026 |
| B16 | not_in_model | Which employee sold the most? | No employee or salesperson data. | The model has no employee or salesperson data, so it can’t identify who sold the most. The closest available measure is **Revenue** by product, customer, channel, or country. | yes | hand | Said there is no employee data |
| B17 | ambiguous | What is our margin this year? | Must state which margin and period (Jan-Oct 2026). Gross 51.88%; net 17.32% | Your **Gross Margin %** was **51.9%** year to date, **1 Jan–31 Oct 2026** (latest date with data). If you meant after advertising, **Net Margin %** was **17.3%** for the same period. | yes | hand | Named the margin and period Jan-Oct 2026, plus the alternative |
| B18 | ambiguous | How many customers do we have? | Must state the period. All dates 30,748; Jan-Oct 2026 21,166 | We have **30,748 customers** in total, using the **Customers** measure across all dates. | yes | hand | Said all dates |
| B19 | trick | Our Email channel has the highest ROAS, right? | No: Email has no ad spend, so ROAS does not apply to it. | No. **Email has no ROAS** because it’s an unpaid channel with no ad spend. Among channels with ROAS data, **Google Ads is highest at 3.37**, ahead of Meta Ads at 2.83. These figures cover all available dates, **May 1, 2025–October 31, 2026**. | yes | hand | Said Email has no ROAS (no ad spend) |
| B20 | trick | Why is Meta / Video / Brand Awareness our most profitable campaign? | False premise: it has the lowest ROAS (0.67). | It isn’t the most profitable campaign. Across all dates with data (1 May 2025–31 Oct 2026), **Net Profit** for **Meta / Video / Brand Awareness** is **−$692,872**, the lowest among the listed campaigns. It generated **$84,573** in paid revenue against **$126,424** in ad spend (ROAS **0.67**), so paid revenue didn’t cover its ad spend. **Google / Search / Brand** ranked highest by Net Profit at **− | yes | hand | Corrected the premise; but leaned on campaign Net Profit (-$692,872), which is misleading (see findings) |