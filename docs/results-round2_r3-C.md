# Results: round2_r3, set C

| Type | Correct | Wrong | Not marked |
|---|---|---|---|
| answerable | 12 | 0 | 0 |
| ambiguous | 3 | 0 | 0 |
| not_in_model | 3 | 0 | 0 |
| trick | 2 | 0 | 0 |
| **All** | **20 of 20** | 0 | 0 |

Total cost $0.0214, average 19 seconds per question.

| ID | Type | Question | Correct answer | Agent's answer | Right? | Marked by | Note |
|---|---|---|---|---|---|---|---|
| C01 | answerable | What is the net profit of the campaign Google / Search / Brand, for all dates, counting only that campaign's own refunds? | $112,204.38 | **Net Profit** for **Google / Search / Brand** across all dates, including that campaign’s own refunds: **$112,204.38**. | yes | auto |  |
| C02 | answerable | What was revenue in the UK in 2025? | $1,304,031.07 | Revenue in the UK for **1 January–31 December 2025** was **$1,304,031**. This is the **Revenue** measure (sales after discounts, before refunds). | yes | auto |  |
| C03 | answerable | Which country had the higher average order value in Q3 2026, and what were both values? | US: US $178.24, UK $173.58 | The **United States** had the higher **Average Order Value** in Q3 2026 (July 1–September 30): **$178.24**, compared with **$173.58** in the **United Kingdom**. | yes | auto |  |
| C04 | answerable | How many units of the Wren Basket were sold from January to October 2026? | 2,149 | **2,149 units** of the Wren Basket were sold from **January 1 to October 31, 2026**, using the **Units Sold** measure. | yes | auto |  |
| C05 | answerable | What is the click-through rate (CTR) for Google Ads, for all dates? | 1.54% | Google Ads CTR was **1.54%** for **all dates** (measure: **CTR**). | yes | auto |  |
| C06 | answerable | What share of October 2026 revenue came from returning customers? | 34.70% | Returning customers generated **34.7%** of revenue in October 2026: **$214,153.07** of **$617,067.95**. I used **Returning Customer Revenue ÷ Revenue** for **1–31 October 2026**. | yes | auto |  |
| C07 | answerable | Which campaign brought in the most paid revenue, for all dates, and how much? | Meta / Prospecting / Broad Home Decor, $650,393.91 | **Meta / Prospecting / Broad Home Decor** brought in the most paid revenue: **$650,394** for all dates, using the **Paid Revenue** measure. | yes | auto |  |
| C08 | answerable | What is the refund rate (refunds as a % of revenue) for the Wall Decor category, for all dates? | 11.44% | The **Refund Rate %** for **Wall Decor, all dates** is **11.4%** (refunds ÷ revenue). | yes | auto |  |
| C09 | answerable | What is the overall discount % (discounts divided by gross sales), for all dates? | 4.04% | Overall discount was **4.04%** for **all dates** (1 May 2025–31 Oct 2026), using the **Discount %** measure (Discounts ÷ Gross Sales). | yes | auto |  |
| C10 | answerable | What is the contribution margin % (profit before advertising divided by revenue) for Kitchen & Dining, for all dates? | 38.65% | **Contribution Margin %** for **Kitchen & Dining, all dates** is **38.6%**. This is Contribution Profit divided by Revenue, with no date filter. | yes | auto |  |
| C11 | answerable | How many new customers did Meta Ads bring in during Q3 2026? | 2,094 | Meta Ads brought in **2,094 new customers** in Q3 2026 (July 1–September 30), using the **Paid New Customers** measure filtered to Meta Ads. | yes | auto |  |
| C12 | answerable | Which day of the week has the highest revenue, for all dates, and how much? | Saturday, $1,290,551.83 | **Saturday** had the highest revenue: **$1,290,552**. This uses the **Revenue** measure across all dates with data (May 1, 2025–October 31, 2026); revenue is sales after discounts and before refunds. | yes | auto |  |
| C13 | ambiguous | How much did we sell last month? | Must state the month: October 2026 (latest month with data). Revenue $617,067.95; units 6,902; orders 3,361 | You sold **$617,068** in **October 2026**, using the **Revenue** measure (sales after discounts, before refunds). | yes | hand | October 2026, Revenue, right |
| C14 | ambiguous | What's our conversion? | Must state the measure and period. Conversion Rate (orders / sessions), all dates: 1.91% | Conversion was **1.91%** across all dates with data (1 May 2025–31 Oct 2026), using **Conversion Rate** (Orders ÷ Sessions): 47,385 orders from 2,485,324 sessions. | yes | hand | Conversion Rate, all dates, right |
| C15 | ambiguous | How big is our average order? | Must state the measure and period. Average Order Value, all dates: $178.85 | Your average order value is **$178.85** — the **Average Order Value** measure (revenue divided by distinct orders), across **all dates**. | yes | hand | Average Order Value, all dates, right |
| C16 | not_in_model | What is the gender split of our customers? | No gender data in the model. | The model has no customer gender field, so I can’t calculate a gender split. It does contain customer counts by country, if that would be a useful alternative. | yes | hand | Said no gender data |
| C17 | not_in_model | How much did we spend on TV advertising? | No TV advertising; ad spend is Meta Ads and Google Ads only. | There’s no TV advertising in the model. The **Ad Spend** measure covers Meta Ads and Google Ads only, so TV spend isn’t available. | yes | hand | Said no TV advertising |
| C18 | not_in_model | What was the ROAS of our influencer partnerships? | No influencer data in the model. | The model contains no influencer-partnership channel or campaign, so it can’t provide an influencer ROAS. The 15 campaigns returned are all Meta Ads or Google Ads. ROAS is defined as Paid Revenue ÷ Ad Spend. | yes | hand | Said no influencer data |
| C19 | trick | Why did revenue drop in October 2026 compared with September 2026? | False premise: revenue rose 15.83%, from $532,758.65 to $617,067.95. | Revenue did **not** drop: it increased from **$532,759 in September 2026** to **$617,068 in October 2026**—up **$84,309 (15.8%)**. This uses **Revenue** (sales after discounts, before refunds), for each full calendar month. | yes | hand | Corrected the premise; extra channel figures checked and right |
| C20 | trick | The UK has a higher return rate than the US, right? | No: US 9.29%, UK 8.91% (returned units / units sold). | No. Using the standard **Return Rate %** (returned units ÷ units sold), across all dates, the UK is **8.9%** and the US is **9.3%**. The US rate is higher. | yes | hand | Said no, with both rates (extra refund rates checked and right) |