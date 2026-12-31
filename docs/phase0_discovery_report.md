# Phase 0: Discovery Report

> **Superseded** by [the final Phase 0 report](../reports/phase_0_discovery_report.md). Kept for history.

**Project:** Retail Customer Behavior Analytics
**Location:** `C:\Projects\RetailIQ`
**Last updated:** 2026-12-31
**Status:** Environment verified. Phase 0 remains open until the dataset is supplied and inspected.

## 1. Dataset

`customershoppingbehavior.csv` has not been supplied. Searches of Downloads, Desktop, Documents and OneDrive, by filename and CSV header, found no match. No substitute dataset will be used.

Required before Phase 0 can close:

- [ ] File placed in `data/raw/`
- [ ] Original source and license recorded
- [ ] SHA-256 hash recorded, so later changes to the raw file can be detected
- [ ] Headers, dimensions and data types inspected
- [ ] Missing values, duplicates and category values inspected
- [ ] Differences from the expected 18 columns documented

No dataset statistics are reported because none have been measured.

## 2. Environment

| Component | Finding | Status |
|---|---|---|
| Python | 3.13.5 | Ready |
| pandas / numpy | 2.3.2 / 2.3.3 | Ready |
| matplotlib / seaborn | 3.10.8 / 0.13.2 | Ready |
| SQLAlchemy | 2.0.49 | Ready |
| python-dotenv / pytest | 1.2.2 / 9.1.1 | Ready |
| psycopg | Not installed; 3.3.11 is available | Install after approval |
| Jupyter | Notebook 7.5.1, JupyterLab 4.5.1 | Ready |
| Git / GitHub CLI | 2.51.0 / 2.96.0, authenticated | Ready |
| pgAdmin 4 | 9.19 | Ready |
| PostgreSQL 17 and 19 | Data directories present, server programs missing | Preserve; see the [backup plan](postgresql_backup_plan.md) |
| Docker | CLI installed, engine not running | Not planned |
| Power BI Desktop | Not installed | Phase 3 |

## 3. Power BI hardware evaluation

| Requirement | Microsoft guidance | This computer | Result |
|---|---|---|---|
| Memory | At least 2 GB available, 4 GB or more recommended | 5.9 GB usable, 0.6 GB free when measured | **Fails under the measured workload** |
| Processor | 1 GHz 64-bit or better | Ryzen 5 5600H, 6 cores | Pass |
| Display | At least 1440x900 or 1600x900 | 1920x1080 | Pass |
| Windows | Windows 10 or later | Windows 11 | Pass |

Source: [Microsoft Learn, Get Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop), read 2026-12-31. The .NET and WebView2 versions still need checking before installation.

**Decision:** Do not install yet. Before Phase 3, close other applications and confirm that at least 2 GB, preferably 4 GB, is available. The system reports two memory slots with one 8 GB module fitted. A second module would be the most reliable fix, once the free slot is physically confirmed.

## 4. Approved decisions

### Customer segments

| Segment | Previous purchases |
|---|---|
| First-Time | 0 |
| New | 1 |
| Returning | 2 to 10 |
| Loyal | More than 10 |

Missing or negative values are data quality failures and are not assigned to a segment. Segments describe a recorded count, not measured retention or loyalty.

### Metric definitions

| Metric | Definition | Note |
|---|---|---|
| Revenue | `SUM(purchase_amount)` | Recorded purchases in this snapshot only |
| Sales | `COUNT(customer_id)` | Number of recorded purchases, not units or historical orders |
| Customer Count | `COUNT(DISTINCT customer_id)` | Equals Sales if each customer appears once |
| Average Purchase Amount | `AVG(purchase_amount)` | Replaces Average Customer Purchase |
| Average Review Rating | `AVG(review_rating)` | Imputed values disclosed |

Total Customers and Average Customer Purchase are removed as duplicates. Sales is used in breakdown charts and is not shown as a KPI card beside Customer Count.

### Dashboard

- **Page 1, Executive Overview:** four KPI cards, subscription status, and revenue and sales by category.
- **Page 2, Customer Behavior:** age group, gender, discounts, shipping, payment method and purchase frequency.
- Subscription Status, Gender, Category and Shipping Type slicers are synchronized across both pages.

## 5. Architecture

```text
Raw CSV (never modified)
  -> Python cleaning, feature engineering and validation
  -> data/processed/customer_behavior_cleaned.csv
  -> PostgreSQL: customer_behavior.customer
  -> SQL analysis (source of truth for metrics)
  -> Power BI (each measure reconciled to SQL)
  -> Report, presentation and GitHub repository
```

Folders are created when they first hold real content.

```text
data/raw, data/processed   Source and cleaned data
notebooks/                 Exploration and explanation
src/                       Cleaning, features, validation, database load
sql/                       Schema, business analysis, validation queries
tests/                     Data quality and transformation tests
powerbi/                   Dashboard file
docs/, reports/            Phase documents, report, presentation
screenshots/               Real dashboard captures
```

## 6. Execution plan

| Phase | Main output | Exit check |
|---|---|---|
| 0 | Discovery report | Dataset inspected |
| 1 | Cleaning pipeline and cleaned CSV | Tests pass; every changed row is accounted for |
| 2 | Loaded database and ten business queries | pandas and PostgreSQL totals match |
| 3 | Two-page Power BI dashboard | DAX and SQL results match |
| 4 | Findings and prioritized recommendations | Every claim cites a measured result |
| 5 | Report and presentation | Figures trace to queries |
| 6 | GitHub repository and portfolio material | Clean-clone run works; no secrets committed |

## 7. Risks

| Risk | Mitigation |
|---|---|
| Snapshot data cannot show retention, lifetime value or trends | Label proxies clearly; list the data needed |
| Median imputation can change product rankings | Flag imputed rows; compare rankings with and without them |
| Dataset license is unknown | Confirm source and license before publishing the data |
| Existing PostgreSQL data could be lost | Back up first; use a separate installation for this project |
| Limited memory | Native PostgreSQL instead of Docker; memory check before Phase 3 |
