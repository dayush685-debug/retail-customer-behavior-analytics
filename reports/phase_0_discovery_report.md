# Phase 0 Discovery Report

**Project:** Retail Customer Behavior Analytics
**Location:** `C:\Projects\RetailIQ`
**Date:** 2026-12-31
**Status:** Complete, awaiting approval for Phase 1

## Summary

- The dataset was downloaded and verified: 3,900 rows, 18 columns, 37 missing review ratings, no duplicate customers.
- The data is very probably **synthetic**. A Kaggle dataset with the same subject, fields and row count states that it was generated using ChatGPT. Findings must be presented as a demonstration, not as real customer behavior.
- Subscription, discount and gender are **structurally entangled**. Every subscriber is male and received a discount, and no female customer has either. Their separate effects cannot be compared cleanly.
- PostgreSQL has no working server, and Power BI Desktop is not installed. Neither blocks Phase 1.

## 1. Environment audit

| Component | Finding | Status |
|---|---|---|
| Python | 3.13.5 | Ready |
| pandas / numpy | 2.3.2 / 2.3.3 | Ready |
| matplotlib / seaborn | 3.10.8 / 0.13.2 | Ready |
| SQLAlchemy / python-dotenv / pytest | 2.0.49 / 1.2.2 / 9.1.1 | Ready |
| psycopg | Not installed | Needed in Phase 2 |
| Jupyter | Notebook 7.5.1, JupyterLab 4.5.1 | Ready |
| Git / GitHub CLI | 2.51.0 / 2.96.0, authenticated | Ready |
| pgAdmin 4 | 9.19 | Ready |
| PostgreSQL 17 and 19 | Data directories only; server programs missing | Blocks Phase 2 |
| Power BI Desktop | Not installed | Blocks Phase 3 |

## 2. Project migration

- The project was copied from OneDrive to `C:\Projects\RetailIQ`. The destination did not exist beforehand, so nothing was overwritten.
- The source held one file. Its SHA-256 hash matched after copying.
- The source had no Git history, notebooks or configuration files. The project is **not yet a Git repository**.
- The original OneDrive folder is unchanged.

## 3. Dataset provenance

| Item | Value |
|---|---|
| Repository | https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI |
| Commit | `c84947aa1b11942af00c8fce36ccd4c3e2c07f9c` (2025-10-15) |
| Original filename | `customer_shopping_behavior.csv` |
| Local file | `data/raw/customershoppingbehavior.csv` |
| Size | 416,506 bytes |
| SHA-256 | `d1f0b8e906cde9d909361ea28f08b0f33e74659ed4a42cd1d747fd9db2ffa701` |
| Git blob hash | Matches the repository (`e04e28f1e36640b586d9daabc936b6be408dbd42`) |

Pinned download URL:
`https://raw.githubusercontent.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI/c84947aa1b11942af00c8fce36ccd4c3e2c07f9c/customer_shopping_behavior.csv`

**Probable upstream source.** The repository does not say where its data came from. The [Customer Shopping Trends Dataset](https://www.kaggle.com/datasets/iamsouravbanerjee/customer-shopping-trends-dataset) by Sourav Banerjee describes the same fields and 3,900 records. Its author calls it "a synthetic creation generated using ChatGPT". The two files were not compared, so the link is probable rather than proven.

Two definitions from that page matter if the link holds:

- **Previous Purchases** excludes the current transaction.
- **Payment Method** is the customer's *preferred* method, not necessarily the one used.

## 4. Licensing assessment

| Source | Stated license | What it establishes |
|---|---|---|
| GitHub repository | MIT | Covers the repository; it does not identify the data's origin or rights holder |
| Probable Kaggle source | "Other (specified in description)" | The description contains no license terms |

**Conclusion:** Permission to redistribute the CSV is **not verified**. The data folders are excluded from Git. The public repository should link to the source and give the download steps and hash. This is a cautious reading, not legal advice.

## 5. Dataset structure and quality

Reproduce these results with `python src/audit_raw_data.py`.

### Structure

| Column | Type | Missing | Distinct values |
|---|---|---:|---:|
| Customer ID | integer | 0 | 3,900 |
| Age | integer | 0 | 53 |
| Gender | text | 0 | 2 |
| Item Purchased | text | 0 | 25 |
| Category | text | 0 | 4 |
| Purchase Amount (USD) | integer | 0 | 81 |
| Location | text | 0 | 50 |
| Size | text | 0 | 4 |
| Color | text | 0 | 25 |
| Season | text | 0 | 4 |
| Review Rating | decimal | **37 (0.95%)** | 26 |
| Subscription Status | text | 0 | 2 |
| Shipping Type | text | 0 | 6 |
| Discount Applied | text | 0 | 2 |
| Promo Code Used | text | 0 | 2 |
| Previous Purchases | integer | 0 | 50 |
| Payment Method | text | 0 | 6 |
| Frequency of Purchases | text | 0 | 7 |

The file is UTF-8 with a byte-order mark and Windows line endings.

### Descriptive statistics

| Column | Count | Mean | Std. dev. | Min | 25% | Median | 75% | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Age | 3,900 | 44.07 | 15.21 | 18 | 31 | 44 | 57 | 70 |
| Purchase Amount (USD) | 3,900 | 59.76 | 23.69 | 20 | 39 | 60 | 81 | 100 |
| Review Rating | 3,863 | 3.75 | 0.72 | 2.5 | 3.1 | 3.8 | 4.4 | 5.0 |
| Previous Purchases | 3,900 | 25.35 | 14.45 | 1 | 13 | 25 | 38 | 50 |

Total recorded purchase amount: **$233,081**.

### Duplicates and consistency

- Full-row duplicates, duplicate customer IDs, and rows identical apart from ID: 0 of each.
- No stray spaces or capitalization variants in any text column.
- Each item belongs to exactly one category.
- No outliers under the 1.5 x IQR rule in any numeric column.

### Category values

| Column | Values (count) |
|---|---|
| Gender | Male 2,652; Female 1,248 |
| Category | Clothing 1,737; Accessories 1,240; Footwear 599; Outerwear 324 |
| Size | M 1,755; L 1,053; S 663; XL 429 |
| Season | Spring 999; Fall 975; Winter 971; Summer 955 |
| Subscription Status | No 2,847; Yes 1,053 |
| Discount Applied | No 2,223; Yes 1,677 |
| Promo Code Used | No 2,223; Yes 1,677 |
| Shipping Type | Free Shipping 675; Standard 654; Store Pickup 650; Next Day Air 648; Express 646; 2-Day Shipping 627 |
| Payment Method | PayPal 677; Credit Card 671; Cash 670; Debit Card 636; Venmo 634; Bank Transfer 612 |
| Frequency of Purchases | Every 3 Months 584; Annually 572; Quarterly 563; Monthly 553; Bi-Weekly 547; Fortnightly 542; Weekly 539 |

Items range from 124 purchases (Jeans) to 171 (Blouse, Pants and Jewelry). Locations range from 63 (Kansas, Rhode Island) to 96 (Montana).

### Data quality observations

**1. Subscription, discount and gender are entangled.**

| | Customers | Subscribers | Discounted |
|---|---:|---:|---:|
| Male | 2,652 | 1,053 | 1,677 |
| Female | 1,248 | 0 | 0 |

All 1,053 subscribers received a discount. A plain subscriber comparison therefore also compares men with a mixed group, and discounted with mostly undiscounted purchases. The least confounded subscription comparison is among discounted men: 1,053 subscribers and 624 non-subscribers.

**2. The file is sorted into blocks.** IDs 1 to 1,053 are the subscribers, 1 to 1,677 the discounted purchases, and 1 to 2,652 the men. Real customer records would not normally arrive this way.

**3. Numeric columns look randomly generated.** Age, purchase amount and previous purchases contain every integer in their range, with spreads close to an equal-chance distribution (for example 14.45 observed against 14.43 expected for previous purchases). Every pairwise correlation among numeric columns lies between -0.03 and 0.04. Many comparisons may show no meaningful difference, and that must be reported honestly.

**4. Missing ratings are concentrated.** All 37 fall at or below ID 1,371, so all belong to men with discounted purchases. They are not spread evenly across the file. Category medians are 3.7 for Clothing and 3.8 for the others.

**5. Discount Applied and Promo Code Used are identical on every row.** The promo column can be removed as planned.

**6. Frequency labels overlap.** "Quarterly" and "Every 3 Months" mean the same interval. "Bi-Weekly" is ambiguous but probably equals "Fortnightly".

**7. Segments are unbalanced.** First-Time 0, New 83 (2.1%), Returning 701 (18.0%), Loyal 3,116 (79.9%). If Previous Purchases excludes the current transaction, a "New" customer is making a second purchase.

**8. Accessories such as jewelry carry S to XL sizes.** Size is not reliable for product conclusions there.

## 6. Project architecture

```text
Raw CSV (never modified)
  -> Python cleaning, feature engineering and validation
  -> data/processed/customer_behavior_cleaned.csv
  -> PostgreSQL: customer_behavior.customer
  -> SQL analysis (source of truth for metrics)
  -> Power BI (each measure reconciled to SQL)
  -> Report, presentation and GitHub repository
```

Folders: `data/raw`, `data/processed`, `notebooks`, `src`, `sql`, `powerbi`, `reports`, `screenshots`, `tests`, `docs`.

### Approved definitions

| Item | Definition |
|---|---|
| Revenue | `SUM(purchase_amount)`, recorded purchases in this snapshot only |
| Sales | `COUNT(customer_id)`, number of recorded purchases |
| Customer Count | `COUNT(DISTINCT customer_id)`; equals Sales in this dataset |
| Segments | First-Time 0; New 1; Returning 2 to 10; Loyal more than 10 |
| Removed measures | Total Customers; Average Customer Purchase |
| Dashboard | Page 1 Executive Overview; Page 2 Customer Behavior |

## 7. PostgreSQL risks

- Versions 17 and 19 have intact-looking data directories but no server programs. Version 19's log shows its program files disappearing while it was running on 2026-12-09. The cause is unknown.
- Neither directory contains a separately created database, but the default `postgres` database may hold tables.
- Nothing was changed, and **no backup exists yet**.
- The non-destructive procedure is in the [backup plan](../docs/postgresql_backup_plan.md). All repair work belongs to Phase 2 and needs separate approval.

## 8. Power BI readiness

| Requirement | Microsoft guidance | This computer | Result |
|---|---|---|---|
| Memory | At least 2 GB available, 4 GB or more recommended | 5.9 GB usable, 0.6 GB free when measured | **Fail as measured** |
| Processor | 1 GHz 64-bit or better | Ryzen 5 5600H | Pass |
| Display | At least 1440x900 or 1600x900 | 1920x1080 | Pass |
| Windows | Windows 10 or later | Windows 11 | Pass |
| .NET Framework | 4.7.2 or later | 4.8.1 or later | Pass |
| WebView2 | 95.0.1020.30 or later | 159.0.4402.78 | Pass |

Source: [Microsoft Learn](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop).

**Recommended approach for Phase 3:** close browsers and editors, confirm at least 2 GB is free, then install Power BI Desktop with approval. Use Import mode, which suits a table this small and lets PostgreSQL be closed after loading. If memory is still short, add RAM; Windows reports two slots with one in use.

## 9. Outstanding blockers

| Item | Blocks | Resolution |
|---|---|---|
| No working PostgreSQL server | Phase 2 | Approve backup and a separate installation |
| Power BI not installed; low free memory | Phase 3 | Free memory, then approve installation |
| Redistribution rights unverified | Publishing the CSV | Link to the source instead |
| Project is not a Git repository | Version history | Approve `git init` at the start of Phase 1 |

Nothing blocks Phase 1.

## 10. Phase 1 execution plan

1. Write the business problem statement, stakeholders, KPIs and question-to-metric mapping.
2. Pin dependencies and create a virtual environment.
3. Explore the data in a notebook, with charts and written interpretation.
4. Build the cleaning module: column names, category-median ratings with an `is_rating_imputed` flag, and removal of the promo column.
5. Build features: age groups, purchase frequency days and customer segments.
6. Write automated data quality tests and a before-and-after report.
7. Save the cleaned dataset and confirm a repeat run gives an identical file.

Proposed rules:

- **Frequency days:** Weekly 7; Fortnightly and Bi-Weekly 14; Monthly 30; Quarterly and Every 3 Months 90; Annually 365.
- **Age groups from `qcut`:** 18 to 31 (1,028), 32 to 44 (942), 45 to 57 (986), 58 to 70 (944). Groups are not exactly equal because customers of the same age stay together. There are no duplicate boundaries.
