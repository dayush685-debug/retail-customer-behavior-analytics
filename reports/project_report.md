# Retail Customer Behavior Analytics

**Project report**

> **The data is very probably synthetic.** This report shows how the analysis would guide a retail company. It is not evidence about real customers and should not drive real decisions.

## 1. Executive summary

A retail company wants to know who buys what, whether discounts and subscriptions work, and where to focus next. We cleaned one snapshot of 3,900 customers, analyzed it in PostgreSQL and built a two-page Power BI dashboard.

**No customer group clearly spends more.** The average purchase is $59.76, and none of the 12 groupings we tested shows a clear difference. Revenue in this snapshot follows the number of purchases, not the type of customer.

- **Discounts:** 43.0% of purchases are discounted, with no sign of larger purchases.
- **Women:** none of the 1,248 women has a subscription or a discount. This may be a gap in the offer, an error or a sign of synthetic data.
- **Missing evidence:** the data has no dates or costs, so growth, retention, lifetime value and profit cannot be measured.

**We recommend three first steps:** find out why women are missing from both programs, collect dated transactions and costs, and test discounts in a controlled experiment before changing them.

## 2. Business problem

The company wants to increase revenue, improve engagement and use discounts better, but has no shared, reliable view of its customers. The central question is:

> How can the company use customer shopping data to identify purchasing patterns, understand preferences, improve engagement, refine pricing and promotions, and support long-term loyalty?

| Stakeholder | Decision to support |
|---|---|
| Executive leadership | Where to focus investment |
| Marketing | Which customers to target |
| Merchandising | Which products to feature |
| Pricing and promotions | Whether discounts deserve testing |
| Subscription team | How to design a growth test |
| Operations | Which delivery options matter |

## 3. Dataset description

The file has 3,900 rows and 18 columns. Each row is one customer and their latest recorded purchase.

| Subject | Fields |
|---|---|
| Customer | ID, age (18 to 70), gender, location (US state) |
| Purchase | Product, category, amount in US dollars, size, color, season |
| Terms | Shipping type, payment method, discount, promo code |
| Relationship | Subscription, previous purchases, purchase frequency, review rating |

**Source:** a [public GitHub repository](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI), pinned to one commit and verified by checksum. The raw file is unchanged.

**Origin:** the fields and row count match a Kaggle dataset whose author describes it as synthetic. We did not compare the two files directly, so this is very probable but not proven. Rights to redistribute the data are not verified, so the project does not include the data file.

## 4. Data limitations

| Limitation | What it prevents |
|---|---|
| Very probably synthetic | Applying the results to real customers |
| One purchase per customer | Studying baskets, cross-buying or changes over time |
| No dates | Measuring growth, retention or churn |
| No costs or list prices | Measuring profit or discount size |
| Only men have discounts and subscriptions | Comparing those programs fairly across all customers |
| `previous_purchases` is a count without dates | Treating "loyal" as measured loyalty |

## 5. Methodology

```text
Raw CSV  ->  Python cleaning and features  ->  PostgreSQL  ->  SQL analysis  ->  Power BI  ->  Insights
             26 automated checks               every cell      10 business      1,727 values   12 groupings
                                               compared        questions        matched        tested
```

Each stage is checked against the one before it. A final set of permutation tests asks whether the differences between groups could be chance. Because we tested 12 groupings, we adjusted the results for multiple testing (Holm method).

| Term | Meaning |
|---|---|
| Revenue | Sum of recorded purchase amounts in this snapshot |
| Sales | Number of recorded purchases |
| Clear difference | Adjusted p-value below 0.05 |
| 95% interval | Range of differences consistent with the data |

## 6. Python data cleaning

| Measure | Raw | Cleaned |
|---|---:|---:|
| Rows | 3,900 | 3,900 |
| Columns | 18 | 21 |
| Missing values | 37 | 0 |
| Total purchase amount | $233,081 | $233,081 |
| Mean review rating | 3.7501 | 3.7501 |
| Standard deviation of rating | 0.7170 | 0.7136 |

- **Missing ratings:** 37 ratings (0.95%) were filled with the median of their category and marked in `is_rating_imputed`. The median resists extreme values, and the flag allows results to be checked without the filled rows.
- **Duplicates:** none were found, and no rows were deleted.
- **Redundant column:** `promo_code_used` matched `discount_applied` on every row, so it was removed.

```python
out["is_rating_imputed"] = out["review_rating"].isna()
row_medians = out.groupby("category")["review_rating"].transform("median")
out["review_rating"] = out["review_rating"].fillna(row_medians)
```

All 26 quality checks pass after cleaning. Details are in the [data quality report](data_quality_report.md).

## 7. Feature engineering

| Feature | Rule | Result |
|---|---|---|
| `age_group` | Four groups of similar size, split at age quartiles | 18–31: 1,028; 32–44: 942; 45–57: 986; 58–70: 944 |
| `purchase_frequency_days` | Typical interval for each label; labels with the same meaning combined | 7, 14, 30, 90 or 365 days |
| `customer_segment` | Previous purchases: 0, 1, 2 to 10, more than 10 | First-Time 0; New 83; Returning 701; Loyal 3,116 |

No customer has zero previous purchases, so First-Time is empty. We kept it because future data may contain first purchases.

## 8. Database architecture

The cleaned data is stored in one PostgreSQL 18 table, `customer`. One table is enough because each row is one customer and one purchase.

- **Accuracy:** money uses an exact decimal type, every column is required, and rules reject invalid values.
- **Safe loading:** all steps run in one transaction. If any cell differs from the cleaned file, the load is canceled.
- **Access:** analysis and Power BI use a read-only account. Passwords are kept outside the code.
- **Indexes:** only the primary key is kept. PostgreSQL ignored an index on category because the business queries read most of the table. In a 390,000-row test, an index cut a search for one state from 66.8 ms to 31.1 ms, so indexes may be worth adding as data grows.

With real transaction history, we would move to a star schema with separate sales, customer, product and date tables. See the [database guide](../docs/database_guide.md).

## 9. SQL analysis

| # | Question | Answer |
|---:|---|---|
| 1 | Revenue by gender | Men $157,890 (67.7%); women $75,191 (32.3%) |
| 2 | Discounted customers at or above average spend | 839 of 1,677 (50.0%) |
| 3 | Five highest-rated products | Gloves 3.86, Sandals 3.84, Boots 3.82, Hat 3.80, Skirt 3.78 |
| 4 | Express and Standard shipping | $60.48 and $58.46 per purchase |
| 5 | Subscribers and non-subscribers | 1,053 at $59.49; 2,847 at $59.87 |
| 6 | Highest discount shares | Hat 50.0%, Sneakers 49.7%, Coat 49.1%, Sweater 48.2%, Pants 47.4% |
| 7 | Customer segments | Loyal 79.9%, Returning 18.0%, New 2.1% |
| 8 | Best sellers in each category | Blouse and Pants tie (171), Jewelry (171), Jacket (163), Sandals (160) |
| 9 | Repeat buyers (more than 5 previous purchases) | 91.0% of subscribers; 88.4% of others |
| 10 | Revenue by age group | From $55,763 (58–70) to $62,143 (18–31) |

Question 8 shows the style used: a named step counts sales, then a window function ranks products within each category. This is shortened; the full query also reports ties.

```sql
WITH product_sales AS (
    SELECT category, item_purchased, COUNT(customer_id) AS sales
    FROM customer
    GROUP BY category, item_purchased
),
ranked AS (
    SELECT category, item_purchased, sales,
           ROW_NUMBER() OVER (
               PARTITION BY category ORDER BY sales DESC, item_purchased
           ) AS position
    FROM product_sales
)
SELECT category, position, item_purchased, sales
FROM ranked
WHERE position <= 3
ORDER BY category, position;
```

Full results are in [SQL analysis results](sql_analysis_results.md).

## 10. Power BI dashboard

The dashboard has two pages. Four filters (subscription, gender, category and shipping) apply to both.

**Executive Overview** shows the headline figures and category performance.

![Executive Overview page of the Power BI dashboard](../screenshots/executive_overview.png)

**Customer Behavior** shows who buys and on what terms.

![Customer Behavior page of the Power BI dashboard](../screenshots/customer_behavior.png)

We compared 1,727 dashboard values with separate SQL calculations, in total and under different filters. All matched. See the [validation report](dax_validation.md).

## 11. Key findings

### Average spend does not clearly differ between groups

| Grouping | Lowest average | Highest average | Clear difference? |
|---|---|---|---|
| Gender | Men $59.54 | Women $60.25 | No |
| Age group | 58–70: $59.07 | 18–31: $60.45 | No |
| Segment | New $58.47 | Returning $60.93 | No |
| Subscription | Yes $59.49 | No $59.87 | No |
| Shipping | Standard $58.46 | 2-Day $60.73 | No |
| Season | Summer $58.41 | Fall $61.56 | No (closest, adjusted p = 0.098) |

The other six groupings also show no clear difference. This does not prove that groups are equal; small differences may exist that this data cannot detect.

### Clothing leads because it has more products

| Category | Revenue | Share | Products | Sales per product |
|---|---:|---:|---:|---:|
| Clothing | $104,264 | 44.7% | 11 | 157.9 |
| Accessories | $74,200 | 31.8% | 8 | 155.0 |
| Footwear | $36,093 | 15.5% | 4 | 149.8 |
| Outerwear | $18,524 | 7.9% | 2 | 162.0 |

### Discounts are common, with no sign of larger purchases

Discounted purchases bring $99,411, or 42.7% of revenue. Among men, the only group receiving discounts, they average $0.70 less than other purchases (95% interval: $2.59 less to $1.19 more). The data cannot show whether discounts attract extra purchases.

### No woman has a subscription or a discount

Among 2,652 men, 1,053 subscribe and 1,677 bought at a discount. Among 1,248 women, the count is zero for both. A split this complete suggests an eligibility rule, a recording error or synthetic data, not customer choice.

### Subscribers do not clearly spend more

The fairest comparison is among discounted men. Subscribers average $0.57 more (95% interval: $1.78 less to $2.92 more). They are slightly more often repeat buyers (91.0% against 88.0%), but the evidence is borderline and we do not know which came first.

## 12. Business recommendations

| Priority | Action | Why | Measure of success |
|---:|---|---|---|
| 1 | Find out why women have no subscriptions or discounts | 0 of 1,248 women | Subscription rate by gender |
| 2 | Collect dated transactions and costs | Growth, retention and profit cannot be measured today | Share of orders with complete fields |
| 3 | Test discounts with a random control group | 43.0% of purchases discounted, benefit unknown | Margin per customer offered |
| 3 | Redefine the loyalty tiers | "Loyal" covers 79.9% of customers | Repeat purchase rate within 90 days |
| 5 | Keep the current product range for now | Sales and rating differences are within chance | Margin and return rate per product |
| 5 | Do not promote Express shipping to raise spend | No clear difference from Standard | Shipping cost as a share of order value |
| 7 | Test Accessories suggestions for Clothing buyers | Average spend differs little by customer type | Items per order |

Priority combines impact, feasibility and confidence, which are the analyst's judgment. Evidence, risks and data needs for each action are in the [business insights report](business_insights.md).

A discount test would need about 2,202 customers in each group to detect a $2 change in average purchase.

## 13. Risks and limitations

| Risk | Response |
|---|---|
| Results are mistaken for facts about real customers | The report, dashboard and presentation all state that the data is probably synthetic |
| Links are read as causes | Recommendations ask for tests before changes |
| "No clear difference" is read as "no difference" | Intervals show the size of difference that remains possible |
| Programs limited to men distort comparisons | Discounts and subscriptions are compared among men |
| "Loyal" is read as measured loyalty | It is described as a proxy based on past purchase counts |
| Data is shared without permission | The data file is excluded from the project repository |

Two checks remain incomplete. The gender filter was tested by clicking in Power BI, while the other filters were tested only through queries. The setup has also been run on one computer only.

## 14. Future scope

1. **Dated transactions:** measure retention, compare customer groups over time and estimate lifetime value.
2. **Costs and list prices:** report margin and the true cost of discounts.
3. **Controlled tests:** measure the effect of discounts, subscriptions and product suggestions.
4. **Several years of data:** check whether the seasonal pattern is real.
5. **Automation:** refresh the pipeline on a schedule and alert when a quality check fails.

## 15. Conclusion

The project turns a raw file into consistent figures that match across Python, SQL and Power BI. Its main result is a caution: this data does not support targeting customers by age, gender or segment on the basis of average spend.

The most useful next steps are to resolve the missing women, record dated transactions with costs, and test discounts before changing them. No business impact has been measured.
