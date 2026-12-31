# Methodology

How the raw file becomes the reported results, and how each step is checked. Column and metric definitions are in the [data dictionary](data_dictionary.md).

## Cleaning

The pipeline reads the raw file and never writes to it. It first confirms the file's SHA-256 hash, and it writes nothing if any check on the result fails.

| Transformation | Why it is necessary | Data issue | Effect on the dataset | Validation |
|---|---|---|---|---|
| Rename columns to snake_case | SQL and Python need stable identifiers | Headers contain spaces and symbols | 18 names change; no values change | Names and order must match the expected schema |
| Confirm numeric types | Text in a numeric column would break totals | None found | No change | A wrong type stops the pipeline |
| Remove exact duplicate rows | A repeated row would count a purchase twice | None found | No rows removed | One ID with conflicting details raises an error |
| Fill `review_rating` with the category median | Dropping the rows would lose 37 valid purchases | 37 missing values, all from discounted men with IDs up to 1,371 | 37 values filled and flagged in `is_rating_imputed` | Observed ratings must be unchanged. The effect on product averages is at most 0.0013 |
| Drop `promo_code_used` | Two copies of a field suggest two separate facts | Equals `discount_applied` on every row | One column removed | Dropped only if every row matches |

## Feature engineering

| Feature | Why it is necessary | Rule | Validation |
|---|---|---|---|
| `age_group` | Compares groups of similar size | Age quartiles. Repeated boundaries raise an error | Groups are ordered, do not overlap, and each holds 20% to 30% of customers |
| `purchase_frequency_days` | Seven labels describe only five intervals | Fixed mapping from label to days | A label without a mapping raises an error |
| `customer_segment` | Required by the business brief | 0, 1, 2 to 10, and more than 10 previous purchases | Recalculated separately in Python and SQL. Every customer falls in exactly one segment |

After these steps, 26 quality, feature and reconciliation checks run. Results are in the [data quality report](../reports/data_quality_report.md).

## SQL analysis

Queries are in [`sql/business_analysis.sql`](../sql/business_analysis.sql) and their output in [SQL results](../reports/sql_analysis_results.md). Three rules apply throughout:

- **No double counting.** The primary key allows one row per customer, and no query joins the table to anything that could repeat rows.
- **Explicit denominators.** Each percentage divides by the group on its own row, except where the table below says otherwise.
- **No missing values.** Every column is `NOT NULL` in the schema, so counts and averages use the same rows.

| Query | Design choice | How to read the result |
|---|---|---|
| Q01 Purchase value by gender | Share is of the total for all customers | Men lead because there are more of them; averages are close |
| Q02 Discounted customers at or above average | The threshold is the average of all purchases, not only discounted ones | 839 of 1,677 qualify, about half, as expected if discounts and spend are unrelated |
| Q03 Top rated products | Shows averages with and without imputed ratings | Differences between products are within chance (p = 0.668) |
| Q04 Express and Standard | Includes the standard deviation, about $24 | The $2.01 gap has a 95% interval from -$0.60 to $4.63 |
| Q05 Subscription summary | None | Every subscriber is a discounted man. Use S01 instead |
| Q06 Discount rate by product | Rate is of each product's own purchases | Only men have discounts, so rates depend on each product's share of men |
| Q07 Customer segments | No `ELSE` branch, so an invalid count cannot become Loyal. A fixed list keeps the empty First-Time segment | Segment sizes follow from the cut-offs, not from behavior |
| Q08 Top three per category | `ROW_NUMBER` caps the rows; `RANK` shows ties | Blouse ties with Pants, and Belt with Sunglasses. Outerwear has only two products |
| Q09 Repeat buyers by subscription | Rate is of each subscription group | Non-subscribers have more repeat buyers only because the group is larger |
| Q10 Purchase value by age group | Sorted by youngest age instead of label | Groups are quartiles of this file, not standard life stages |
| S01 Subscribers among discounted men | Holds gender and discount constant | The fairest comparison available, but still not causal |
| S02 Purchase value by category | Shows purchases per product beside the total | The total follows the number of products in each category |
| S03 Purchase frequency | Merges labels with the same meaning | Describes the label, not observed gaps between orders |
| S04 Headline totals | None | Matches the dashboard cards |
| S05 Discounts among men | Holds gender constant; share is of the total for all customers | Does not show whether discounts create purchases |

Tests compare every query with a separate pandas calculation.

## Statistical tests

Results are in [statistical checks](../reports/insight_statistics.md).

- **Permutation tests** compare average purchase across 12 groupings. Purchases are shuffled between groups 5,000 times, and the p-value is the share of shuffles with differences at least as large as the observed one. No assumption about the shape of the data is needed.
- **Holm's adjustment** corrects for running 12 tests. An adjusted p-value below 0.05 counts as a clear difference.
- **Intervals** are 95% normal approximations and are not adjusted.
- **Detectable difference** is the smallest true gap the group sizes would find 80% of the time. It shows what "no clear difference" can and cannot rule out.
- **Generated-data checks** test whether attributes follow row order and whether numeric values are evenly spread.
