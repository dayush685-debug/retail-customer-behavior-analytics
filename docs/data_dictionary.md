# Data Dictionary

## Source

| Item | Value |
|---|---|
| Repository | https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI |
| Commit | `c84947aa1b11942af00c8fce36ccd4c3e2c07f9c` |
| Original filename | `customer_shopping_behavior.csv` |
| Local file | `data/raw/customershoppingbehavior.csv` (416,506 bytes, UTF-8 with byte-order mark) |
| SHA-256 | `d1f0b8e906cde9d909361ea28f08b0f33e74659ed4a42cd1d747fd9db2ffa701` |

The repository does not state where its data came from. The [Customer Shopping Trends Dataset](https://www.kaggle.com/datasets/iamsouravbanerjee/customer-shopping-trends-dataset) on Kaggle describes the same fields and 3,900 records, and its author calls it "a synthetic creation generated using ChatGPT". The two files have not been compared.

**License.** The GitHub repository is MIT licensed, but it does not identify who owns the data. The Kaggle page lists its license as "Other" without terms. Permission to redistribute the file is therefore unverified, and it is excluded from this repository.

## Evidence that the data is generated

- **Attributes follow file order.** IDs 1 to 1,053 are the subscribers, 1 to 1,677 the discounted purchases and 1 to 2,652 the men, with no exceptions.
- **Numbers are evenly spread.** Age, purchase amount and previous purchases cannot be told apart from integers drawn with equal probability (p = 0.83, 0.56 and 0.31).
- **There are no outliers** in any numeric column. Real purchase amounts usually have a long upper tail.

Calculations are in [statistical checks](../reports/insight_statistics.md).

## Columns

Each row is one customer and one recorded purchase.

| Column | Type | Description |
|---|---|---|
| `customer_id` | integer | Unique, 1 to 3,900 |
| `age` | integer | 18 to 70 |
| `gender` | text | Male, Female |
| `item_purchased` | text | 25 products, each in one category |
| `category` | text | Clothing, Accessories, Footwear, Outerwear |
| `purchase_amount` | number | US dollars, 20 to 100 |
| `location` | text | 50 US states |
| `size`, `color`, `season` | text | 4 sizes, 25 colors, 4 seasons. Season has no year |
| `review_rating` | number | 2.5 to 5.0; 37 missing in the raw file |
| `subscription_status` | text | Yes, No |
| `shipping_type` | text | 6 types |
| `discount_applied` | text | Yes, No |
| `previous_purchases` | integer | 1 to 50 |
| `payment_method` | text | 6 methods |
| `frequency_of_purchases` | text | 7 labels |
| `is_rating_imputed` | boolean | Added: true where a missing rating was filled |
| `age_group` | text | Added: age quartiles (18–31, 32–44, 45–57, 58–70) |
| `purchase_frequency_days` | integer | Added: 7, 14, 30, 90 or 365 |
| `customer_segment` | text | Added: First-Time (0), New (1), Returning (2 to 10), Loyal (more than 10) |

The raw file also has `promo_code_used`. It equals `discount_applied` on every row, so the pipeline drops it.

## Metrics

| Metric | Definition | Read it as |
|---|---|---|
| Recorded purchase value | `SUM(purchase_amount)` | Total of one purchase per customer. Not company revenue: there is no period, and earlier purchases have no amounts |
| Customer count | `COUNT(DISTINCT customer_id)` | Also the number of recorded purchases, because each customer has one |
| Average purchase amount | `AVG(purchase_amount)` | Spend per recorded purchase, not per customer over time |
| Average review rating | `AVG(review_rating)` | Includes 37 imputed values |
| Discounted purchase % | Discounted purchases divided by all purchases | Share of recorded purchases, not of value |
| Subscription % | Subscribers divided by all customers | Follows row order in this file |
| Repeat buyer | `previous_purchases > 5` | A count without dates, not measured retention |
| Customer segment | Bands of `previous_purchases` | A proxy for loyalty |
| Purchase frequency | Interval implied by the label | A stated habit, not a measured gap |

## Assumptions

- `purchase_amount` is what the customer paid. The data does not say whether discounts are already deducted.
- `previous_purchases` excludes the current purchase, as the Kaggle page describes.
- "Bi-Weekly" means every two weeks, like "Fortnightly". It could also mean twice a week.

## Questions this data cannot answer

| Question | Missing data |
|---|---|
| Lifetime value | Amounts and dates of past orders |
| Retention or churn | Order dates |
| Whether discounts create extra purchases | A randomized comparison, list prices and visits without a purchase |
| Whether subscribing changes spend | Subscription start dates and later orders |
| Profitability | Unit costs, returns and shipping costs |
