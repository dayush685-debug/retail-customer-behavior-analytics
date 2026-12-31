# SQL Query Guide

Queries: [`sql/business_analysis.sql`](../sql/business_analysis.sql). Full results: [`reports/sql_analysis_results.md`](../reports/sql_analysis_results.md).

**Read this first.** The data is very probably synthetic, each customer has one recorded purchase, and nothing here proves cause and effect. "Typical spread" below means a standard deviation of about $24, which makes differences of a dollar or two in average purchase hard to separate from chance.

## Q01. How is revenue split by gender?

- **Logic:** Group by gender, then divide each group's revenue by the total with `SUM(SUM(...)) OVER ()`.
- **Why this technique:** The window function adds the overall total to each row without a second query.
- **Output:** One row per gender.
- **Interpretation:** Men account for 67.7% of revenue ($157,890) because there are more of them. The averages are close: $59.54 for men and $60.25 for women.
- **Limitation:** The total reflects who is in the dataset, not who is more valuable.

## Q02. Which discounted customers spent at or above average?

- **Logic:** Filter discounted purchases against the overall average ($59.76).
- **Why this technique:** A scalar subquery recalculates the benchmark whenever the data changes.
- **Output:** One row per customer, 839 rows.
- **Interpretation:** Half of the 1,677 discounted purchases (50.0%) were at or above average.
- **Limitation:** The original price is unknown, so this does not show that discounts raise spending.

## Q03. Which products have the highest average rating?

- **Logic:** Average rating per product, highest five, with a second average that excludes imputed ratings.
- **Why this technique:** `FILTER` calculates both averages in one pass and shows whether imputation matters.
- **Output:** Five rows.
- **Interpretation:** Gloves (3.861), Sandals (3.844), Boots (3.819), Hat (3.801) and Skirt (3.785). The overall mean is 3.75, and imputation does not change the order.
- **Limitation:** The gaps are small for 140 to 160 ratings per product. Do not treat this as a firm ranking.

## Q04. Does average purchase differ between Express and Standard shipping?

- **Logic:** Filter two shipping types and compare averages with their spread.
- **Why this technique:** `STDDEV_SAMP` shows how much purchases vary, which an average hides.
- **Output:** Two rows.
- **Interpretation:** Express averages $60.48 and Standard $58.46, a gap of $2.01 before rounding. An approximate 95% confidence interval runs from -$0.60 to $4.63, so the data does not show a clear difference.
- **Limitation:** Customers choose their shipping, so even a clear gap would not mean Express increases spending.

## Q05. How do subscribers and non-subscribers compare?

- **Logic:** Customers, average and total by subscription status.
- **Why this technique:** A plain `GROUP BY` is enough.
- **Output:** Two rows.
- **Interpretation:** Subscribers are 27.0% of customers and average $59.49, against $59.87 for others.
- **Limitation:** All subscribers are discounted men, so the groups are not comparable. See S01.

## Q06. Which products have the highest share of discounted purchases?

- **Logic:** Count discounted purchases with `CASE`, divide by all purchases, and keep the top five.
- **Why this technique:** Conditional aggregation gets both counts from one scan. `HAVING` excludes products with fewer than 30 sales; every product currently passes.
- **Output:** Five rows.
- **Interpretation:** Hat (50.00%), Sneakers (49.66%), Coat (49.07%), Sweater (48.17%) and Pants (47.37%), against 43.0% overall.
- **Limitation:** A high share does not prove customers would not buy at full price. Only men received discounts, so product shares also depend on the buyer mix.

## Q07. How large is each customer segment?

- **Logic:** Classify customers with `CASE`, then join to a fixed list of segments.
- **Why this technique:** The CTEs separate the rule from the counting. The `LEFT JOIN` keeps First-Time visible with zero customers, and `COALESCE` turns its missing revenue into 0.
- **Output:** Four rows.
- **Interpretation:** Loyal 3,116 (79.9%), Returning 701 (18.0%), New 83 (2.1%), First-Time 0.
- **Limitation:** "Loyal" is a count of past purchases. With 80% of customers in it, the threshold separates very few people.

## Q08. What are the top three products in each category?

- **Logic:** Count sales per product, rank within category, and keep the first three.
- **Why this technique:** `ROW_NUMBER()` guarantees at most three rows per category. Sorting by name breaks ties consistently, and `RANK()` reveals them.
- **Output:** 11 rows, because Outerwear has only two products.
- **Interpretation:** Leaders are Jewelry (171), Blouse and Pants (171 each), Sandals (160) and Jacket (163).
- **Limitation:** Belt ties with Sunglasses, and Blouse ties with Pants, so their order is alphabetical only.

## Q09. Are repeat buyers more likely to subscribe?

- **Logic:** Count customers with more than five previous purchases by subscription status.
- **Why this technique:** `FILTER` keeps the full group size, so a rate can be shown beside the count.
- **Output:** Two rows.
- **Interpretation:** Non-subscribers have more repeat buyers (2,518 against 958) because the group is larger. The rates are close: 88.4% and 91.0%.
- **Limitation:** It is unknown whether customers subscribed before or after their repeat purchases.

## Q10. How does revenue vary by age group?

- **Logic:** Group by age group and sort by youngest age.
- **Why this technique:** Sorting by `MIN(age)` gives life-stage order instead of alphabetical order.
- **Output:** Four rows.
- **Interpretation:** Young Adults bring the most revenue ($62,143) and are also the largest group. Averages range only from $59.07 to $60.45.
- **Limitation:** Age groups are quartiles of this dataset, not standard life stages.

## Supporting queries

**S01. Subscription comparison among discounted men.** This compares like with like. Subscribers average $59.49 and non-subscribers $58.92. The gap of $0.57 is far smaller than its margin of error of about $2.35, so there is no clear difference.

**S02. Revenue by category.** Clothing brings 44.7% of revenue and Accessories 31.8%, together 76.6%. This follows sales volume; averages run from $57.17 (Outerwear) to $60.26 (Footwear).

**S03. Purchase frequency.** Labels that mean the same interval are combined. Average purchase stays between $58.97 and $60.17 at every frequency. Intervals describe the label, not measured time between orders.

## Date analysis

The dataset has no dates, so trends, retention and time between orders cannot be calculated. `season` has no year. With an order timestamp, `date_trunc('month', ordered_at)` would support monthly trends and `LAG(ordered_at)` would measure real gaps between orders.
