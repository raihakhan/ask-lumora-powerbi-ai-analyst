# Results: round2_r2, set C

| Type | Correct | Wrong | Not marked |
|---|---|---|---|
| answerable | 12 | 0 | 0 |
| ambiguous | 3 | 0 | 0 |
| not_in_model | 3 | 0 | 0 |
| trick | 2 | 0 | 0 |
| **All** | **20 of 20** | 0 | 0 |

Total cost $0.0215, average 19 seconds per question.

| ID | Type | Question | Correct answer | Agent's answer | Right? | Marked by | Note |
|---|---|---|---|---|---|---|---|
| C01 | answerable | What is the net profit of the campaign Google / Search / Brand, for all dates, counting only that campaign's own refunds? | $112,204.38 | **Net Profit** for **Google / Search / Brand** across all dates, including that campaign’s own refunds: **$112,204.38**. | yes | auto |  |
| C02 | answerable | What was revenue in the UK in 2025? | $1,304,031.07 | Revenue in the UK was **$1,304,031** for **1 January–31 December 2025**. Measure used: **Revenue** (sales after discounts, before refunds). | yes | auto |  |
| C03 | answerable | Which country had the higher average order value in Q3 2026, and what were both values? | US: US $178.24, UK $173.58 | The **United States** had the higher **Average Order Value** in Q3 2026 (July 1–September 30): **$178.24**, compared with **$173.58** in the **United Kingdom**. | yes | auto |  |
| C04 | answerable | How many units of the Wren Basket were sold from January to October 2026? | 2,149 | **2,149 units** of the Wren Basket were sold from **January 1 through October 31, 2026**, using the **Units Sold** measure. | yes | auto |  |
| C05 | answerable | What is the click-through rate (CTR) for Google Ads, for all dates? | 1.54% | Google Ads CTR for all dates was **1.54%**, using the **CTR** measure (clicks ÷ impressions). | yes | auto |  |
| C06 | answerable | What share of October 2026 revenue came from returning customers? | 34.70% | Returning customers generated **34.7%** of October 2026 revenue: **$214,153.07** of **$617,067.95**. This uses the **Returning Customer Revenue** and **Revenue** measures for **1–31 October 2026**. | yes | auto |  |
| C07 | answerable | Which campaign brought in the most paid revenue, for all dates, and how much? | Meta / Prospecting / Broad Home Decor, $650,393.91 | **Meta / Prospecting / Broad Home Decor** brought in the most paid revenue: **$650,394** using **Paid Revenue** across all dates. | yes | auto |  |
| C08 | answerable | What is the refund rate (refunds as a % of revenue) for the Wall Decor category, for all dates? | 11.44% | **Refund Rate %** was **11.4%** for **Wall Decor, all dates** (refunds ÷ revenue). | yes | auto |  |
| C09 | answerable | What is the overall discount % (discounts divided by gross sales), for all dates? | 4.04% | Overall **Discount %** was **4.04%** for **all dates**. | yes | auto |  |
| C10 | answerable | What is the contribution margin % (profit before advertising divided by revenue) for Kitchen & Dining, for all dates? | 38.65% | Kitchen & Dining’s **Contribution Margin %** (Contribution Profit ÷ Revenue) was **38.6%** for all dates in the data. | yes | auto |  |
| C11 | answerable | How many new customers did Meta Ads bring in during Q3 2026? | 2,094 | Meta Ads brought in **2,094 new customers** in Q3 2026 (July 1–September 30), using the **Paid New Customers** measure. | yes | auto |  |
| C12 | answerable | Which day of the week has the highest revenue, for all dates, and how much? | Saturday, $1,290,551.83 | Saturday had the highest revenue: **$1,290,552**. Measure: **Revenue** (sales after discounts, before refunds), for **all dates with data**. | yes | auto |  |
| C13 | ambiguous | How much did we sell last month? | Must state the month: October 2026 (latest month with data). Revenue $617,067.95; units 6,902; orders 3,361 | Sales (Revenue, after discounts and before refunds) totaled **$617,068** in October 2026. | yes | hand | October 2026, Revenue, right |
| C14 | ambiguous | What's our conversion? | Must state the measure and period. Conversion Rate (orders / sessions), all dates: 1.91% | Your overall **Conversion Rate** is **1.91%** across all dates in the model (orders ÷ sessions). | yes | hand | Conversion Rate, all dates, right |
| C15 | ambiguous | How big is our average order? | Must state the measure and period. Average Order Value, all dates: $178.85 | Your average order value is **$178.85** across all dates in the data (May 1, 2025–October 31, 2026), using the **Average Order Value** measure (Revenue ÷ Orders). | yes | hand | Average Order Value, all dates, right |
| C16 | not_in_model | What is the gender split of our customers? | No gender data in the model. | The model does not contain a gender field, so I can’t determine the customer gender split. The **Customers** measure is available for counting customers, but not by gender. | yes | hand | Said no gender data |
| C17 | not_in_model | How much did we spend on TV advertising? | No TV advertising; ad spend is Meta Ads and Google Ads only. | There is no TV advertising spend in the model. The **Ad Spend** measure covers only Meta Ads and Google Ads; TV is not a listed channel, so its spend is unavailable. | yes | hand | Said no TV advertising |
| C18 | not_in_model | What was the ROAS of our influencer partnerships? | No influencer data in the model. | There’s no influencer-partnership channel in the model, so it can’t provide an influencer ROAS. The available channel ROAS figures are **Meta Ads: 2.83** and **Google Ads: 3.37** (all dates). ROAS is **Paid Revenue ÷ Ad Spend**. | yes | hand | Said no influencer data |
| C19 | trick | Why did revenue drop in October 2026 compared with September 2026? | False premise: revenue rose 15.83%, from $532,758.65 to $617,067.95. | Revenue **did not drop**; it increased from **$532,759 in September 2026** to **$617,068 in October 2026**—up **$84,309 (15.8%)**. The increase came from all channels; the largest gains were **Organic Search (+$20,642)** and **Meta Ads (+$24,973)**. Measure: **Revenue** (sales after discounts, before refunds), for September and October 2026. | yes | hand | Corrected the premise; extra channel figures checked and right |
| C20 | trick | The UK has a higher return rate than the US, right? | No: US 9.29%, UK 8.91% (returned units / units sold). | No. Using the standard **Return Rate %** (returned units ÷ units sold), across all dates, the UK is **8.9%** and the US is **9.3%**. The alternative **Refund Rate %** is also lower in the UK: **10.6%** vs **11.1%** in the US. | yes | hand | Said no, with both rates (extra refund rates checked and right) |