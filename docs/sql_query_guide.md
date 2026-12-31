# SQL Query Guide

Queries are in [`sql/business_analysis.sql`](../sql/business_analysis.sql) and their output in [SQL results](../reports/sql_analysis_results.md). This guide covers the choices that are not obvious from the SQL and how far each result can be trusted.

| Query | Design choice | Caution |
|---|---|---|
| Q01 Revenue by gender | `SUM(SUM(...)) OVER ()` adds the total without a second query | Men lead because there are more of them; averages are close |
| Q02 Discounted customers at or above average | The threshold is a subquery, so it follows the data | Half of discounted purchases qualify, as expected if discounts and spend are unrelated |
| Q03 Top rated products | Shows averages with and without imputed ratings | Differences between products are within chance (p = 0.668) |
| Q04 Express and Standard | Includes the standard deviation, which is about $24 | The $2.01 gap has an interval from -$0.60 to $4.63 |
| Q05 Subscription summary | None | Every subscriber is a discounted man. Use S01 instead |
| Q06 Discount rate by product | `HAVING` excludes products with under 30 sales. All 25 pass today | Only men have discounts, so rates depend on each product's share of men |
| Q07 Customer segments | `LEFT JOIN` from a fixed list keeps the empty First-Time segment | Segment sizes follow from the cut-offs, not from behavior |
| Q08 Top three per category | `ROW_NUMBER` caps the rows; `RANK` shows ties | Blouse ties with Pants, and Belt with Sunglasses. Outerwear has only two products |
| Q09 Repeat buyers by subscription | `FILTER` returns the count and the rate together | Non-subscribers have more repeat buyers only because the group is larger |
| Q10 Revenue by age group | Sorted by youngest age instead of label | Groups are quartiles of this file, not standard life stages |
| S01 Subscribers among discounted men | Holds gender and discount constant | The fairest comparison available, but still not causal |
| S02 Revenue by category | Shows sales per product beside revenue | Revenue follows the number of products in each category |
| S03 Purchase frequency | Merges labels with the same meaning | Describes the label, not observed order gaps |
| S04 Headline totals | None | Rates match the dashboard cards |
| S05 Discounts among men | Holds gender constant, because only men have discounts | Does not show whether discounts create sales |
