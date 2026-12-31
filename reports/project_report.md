# RetailIQ: Retail Customer Behavior Analysis

**Project report**

## Summary

This analysis asks which customers, products and offers a retailer should focus on, using a snapshot of 3,900 recorded purchases worth $233,081.

That total is the **recorded purchase value**: one purchase per customer, with no dates. It is not the revenue of a company or a period.

**The data does not support targeting any customer group.** The average purchase is $59.76. None of the 12 groupings tested, including age, gender, category and season, shows a clear difference.

**The data itself is very probably generated, and that decides how the results can be used.** Subscribers, discounts and men each occupy the first rows of the file without a single exception. Patterns involving those fields describe how the file was made, not how customers behave.

The recommendation is to fix the evidence before changing the business: trace where the program fields come from, record dated orders with costs, then test discounts in an experiment. Nothing here should be applied to real customers.

## 1. Business questions

| Decision | Question | Answer from this data |
|---|---|---|
| Whom to target | Do some customers spend more per purchase? | No clear difference |
| What to feature | Which categories lead? | Clothing brings 44.7% of recorded purchase value, in line with its number of products |
| Discounts | Do discounts go with larger purchases? | No sign of it; the effect on purchase volume is unknown |
| Subscriptions | Do subscribers spend more? | No clear difference in the fairest comparison |
| Loyalty | Who are the most loyal customers? | The segment cannot say; its size follows from its definition |

## 2. Data

Each row is one customer and one recorded purchase, with 18 columns covering the customer, product, price, shipping, payment, discount and subscription. There are no dates, costs or list prices. The [data dictionary](../docs/data_dictionary.md) documents the source, columns, definitions and license.

### Gender, discount and subscription follow file order

![Men, discounts and subscribers each fill one unbroken block of customer IDs](figures/file_blocks.png)

IDs 1 to 1,053 are the subscribers, 1 to 1,677 the discounted purchases and 1 to 2,652 the men. Two consequences follow:

- **"No woman subscribes or gets a discount" is not a finding about women.** The 1,248 women are simply the last rows, after both blocks end.
- **The three fields cannot be separated.** Every subscriber is a discounted man, so a plain comparison of subscribers with everyone else mixes three effects.

Age, purchase amount and previous purchases are also spread as evenly as random integers. Similar group averages are what such data would produce.

## 3. Method

The [methodology](../docs/methodology.md) explains each transformation, query and test.

| Step | What was done | Check |
|---|---|---|
| Clean | Filled 37 missing ratings with the category median and flagged them; dropped `promo_code_used`, a copy of `discount_applied`; deleted no rows | 26 quality and reconciliation checks pass |
| Store | Loaded one PostgreSQL table with constraints on every column | Every cell compared with the cleaned file |
| Analyze | Answered ten business questions in SQL | Compared with separate pandas calculations |
| Visualize | Built a two-page Power BI dashboard | 1,570 values match SQL |
| Test | Compared group averages with permutation tests | Adjusted for 12 tests with Holm's method |

**Missing ratings.** All 37 belong to discounted men with IDs up to 1,371, so they are not missing at random across the file. Filling them moves no product average by more than 0.0013, so imputation does not affect the conclusions.

**Permutation tests** shuffle purchases between groups 5,000 times and count how often chance alone produces a difference as large as the real one. They need no assumption about the shape of the data.

**One table is enough** because each customer has one purchase. With order history, a star schema with sales, customer, product and date tables would replace it.

## 4. Findings

### Average purchase does not clearly differ between groups

![Difference between each group's average purchase and that of all other customers, with 95% intervals](figures/spend_differences.png)

Season comes closest. Fall averages $61.56 and Summer $58.41 (p = 0.008), but the result does not hold after adjusting for 12 tests (p = 0.098).

This is not proof that groups are equal. With these sample sizes, a gap between men and women would need to be about $2.28 to be found reliably. Smaller differences could exist.

### Clothing leads because it has more products

| Category | Purchase value | Share | Products | Purchases per product |
|---|---:|---:|---:|---:|
| Clothing | $104,264 | 44.7% | 11 | 157.9 |
| Accessories | $74,200 | 31.8% | 8 | 155.0 |
| Footwear | $36,093 | 15.5% | 4 | 149.8 |
| Outerwear | $18,524 | 7.9% | 2 | 162.0 |

A typical Clothing product sells no better than one in any other category. A large share alone is not a reason to expand the range.

### Discounted purchases are not larger

Discounts apply to 43.0% of purchases. Among men, the only group with discounts, discounted purchases average $0.70 less than others (95% interval: $2.59 less to $1.19 more).

This says nothing about whether discounts bring in purchases that would not otherwise happen. That is the question that matters for profit, and it needs an experiment.

### Subscribers do not clearly spend more

Among discounted men, subscribers average $0.57 more (95% interval: $1.78 less to $2.92 more). They are slightly more often repeat buyers, at 91.0% against 88.0% (p = 0.054). Without dates, it is unknown whether subscribing came before or after those purchases.

### The Loyal segment does not identify loyal customers

![Previous purchases are spread evenly from 1 to 50](figures/previous_purchases.png)

Loyal means more than 10 previous purchases, and it covers 79.9% of customers. An even spread from 1 to 50 would give 80.0%. Moving the cut-off changes the size of the segment but does not make it more informative.

## 5. Dashboard

The dashboard places recorded purchase value beside average purchase, so that large groups are not mistaken for high-spending ones. Four filters apply to both pages.

![Executive Overview page of the Power BI dashboard](../screenshots/executive_overview.png)

![Customer Behavior page of the Power BI dashboard](../screenshots/customer_behavior.png)

## 6. Recommendations

The order follows dependency: each step makes the next one possible. All of them rest on a single snapshot that is very probably generated, so they show how the evidence would be used and are not advice to a real company.

### Recommendation 1: Trace the program fields

| Element | Detail |
|---|---|
| **Observed evidence** | Subscribers are IDs 1 to 1,053, discounts 1 to 1,677 and men 1 to 2,652, without exception. |
| **Interpretation** | The fields follow row order. This points to how the file was produced, not to customer choices. |
| **Business implication** | Any decision about subscriptions, discounts or gender based on these fields could be wrong. |
| **Recommended action** | Find out which system fills each field, and compare a sample of records with that system. |
| **KPI to monitor** | Share of sampled records whose three fields match the source system. |
| **Risk** | The check may confirm that the data is generated, in which case the analysis needs a different source. |
| **Additional data needed** | Name of the source system, the extraction query, and creation dates of customer records. |

### Recommendation 2: Record dated orders with costs

| Element | Detail |
|---|---|
| **Observed evidence** | Each customer has one purchase amount and a count of earlier purchases. There are no dates or costs. |
| **Interpretation** | The file describes one moment. It cannot show change over time or profit. |
| **Business implication** | Growth, retention, lifetime value and margin cannot be managed from this data. |
| **Recommended action** | Store every order line with a date, product, quantity, list price, discount, unit cost and returns. |
| **KPI to monitor** | Share of order lines with all required fields complete. |
| **Risk** | Collection costs time and money, and longer customer histories raise privacy duties. |
| **Additional data needed** | Order history from the sales system, and unit costs from finance. |

### Recommendation 3: Test discounts with a random control group

| Element | Detail |
|---|---|
| **Observed evidence** | Discounts apply to 43.0% of purchases. Among men, discounted purchases average $0.70 less (95% interval: $2.59 less to $1.19 more). |
| **Interpretation** | There is no sign that discounted purchases are larger. Whether discounts bring in extra purchases is unknown. |
| **Business implication** | Discounts may be costing margin without a return, or may be paying for themselves. The data cannot tell which. |
| **Recommended action** | Offer discounts to randomly chosen customers and compare them with a group that gets none. |
| **KPI to monitor** | Margin per customer offered, with conversion rate as the second measure. |
| **Risk** | Some purchases may be lost in the group without discounts, and a test that is too small would settle nothing. |
| **Additional data needed** | List prices, unit costs, visits without a purchase, and the current conversion rate. |

### Recommendation 4: Redefine loyalty

| Element | Detail |
|---|---|
| **Observed evidence** | The Loyal segment, more than 10 previous purchases, covers 79.9% of customers. An even spread from 1 to 50 would give 80.0%. |
| **Interpretation** | The size of the segment comes from its cut-off, not from a distinct group of customers. |
| **Business implication** | Rewards based on it would go to four in five customers. |
| **Recommended action** | Define loyalty by how recently and how often customers order, and set the cut-offs from dated orders. |
| **KPI to monitor** | Repeat purchase rate within 90 days, by loyalty tier. |
| **Risk** | Customers who lose their status may object, so changes need notice. |
| **Additional data needed** | Order dates for at least 12 months, which recommendation 2 provides. |

### What not to act on yet

- **Targeting by age or gender.** No group clearly spends more.
- **Promoting Express shipping.** Its $2.01 gap over Standard could be chance (95% interval: $0.60 less to $4.63 more), and customers choose their own shipping.
- **Cutting low-rated products.** Rating differences between products are within chance (p = 0.668).

**Sizing the discount test.** Detecting a $2 change in average purchase takes about 2,202 customers per group. The test should be judged on conversion and margin, so its size must be recalculated from the company's real baseline rates.

## 7. Limitations

- **Generated data.** The results demonstrate a method. They are not evidence about any market or company.
- **One purchase per customer.** Baskets, cross-selling and change over time cannot be studied.
- **No causal claims.** Every comparison is observational.
- **Unadjusted intervals.** The intervals shown are not corrected for multiple comparisons; the 12 grouping tests are.
- **Age groups depend on this file.** Quartile boundaries would move with new data, so a live report should use fixed ages.

With order history, the next analyses would be cohort retention, lifetime value and baskets.

## Reproducing the results

The [README](../README.md) gives the setup steps. All figures trace to generated reports: [data quality](data_quality_report.md), [SQL results](sql_analysis_results.md), [statistical checks](insight_statistics.md) and [DAX validation](dax_validation.md).
