# Architecture

```mermaid
flowchart LR
    RAW[Raw CSV] --> PIPE[run_pipeline.py]
    PIPE --> CSV[Cleaned CSV]
    CSV --> LOAD[load_to_postgres.py]
    LOAD --> DB[(PostgreSQL)]
    DB --> SQL[run_sql_analysis.py]
    DB --> PBI[Power BI]
    PBI --> CMP[compare_dax_to_sql.py]
    DB --> CMP
    CSV --> STAT[insight_statistics.py]
    CSV --> FIG[make_figures.py]
```

## Components

| Module in `src/` | Responsibility | Output |
|---|---|---|
| `dataset.py` | Project paths and access to the cleaned data | None |
| `data_cleaning.py` | Schema, types, duplicates, missing ratings, redundant column | None |
| `feature_engineering.py` | Derived columns and the business definitions behind them | None |
| `validation.py` | Quality, feature and reconciliation checks | None |
| `run_pipeline.py` | Runs the steps above in order | Cleaned CSV, `data_quality_report.md` |
| `database.py` | Connections and reading of named queries | None |
| `load_to_postgres.py` | Loads and verifies the table | `customer` table |
| `run_sql_analysis.py` | Runs `sql/business_analysis.sql` | `sql_analysis_results.md` |
| `insight_statistics.py` | Statistical tests | `insight_statistics.md` |
| `make_figures.py` | Report figures | `reports/figures/` |
| `compare_dax_to_sql.py` | Compares dashboard measures with SQL | `dax_validation.md` |

The files are scripts run from the project folder, not an installable package.

## Database access

Passwords belong only in `.env`, which Git ignores. `.env.example` lists the required settings without values.

| Role | Access | Used by |
|---|---|---|
| `retail_owner` | Owns the database and table | Loader |
| `retail_reader` | `SELECT` on `customer` only | Analysis, tests and Power BI |
| `postgres` | Administrator | Initial setup only |

## Table design

| Choice | Reason |
|---|---|
| Primary key on `customer_id` | Prevents a customer from being counted twice |
| `numeric(10,2)` for money | Exact; floating-point types can introduce rounding errors in totals |
| `numeric(2,1)` for ratings | Matches the one-decimal scale |
| `NOT NULL` on every column | Cleaning promises complete data, and the database enforces it |
| `CHECK` on fixed lists and ranges | Rejects bad values from any source, not only this pipeline |
| No `CHECK` list for shipping, payment or product | These can change with normal business decisions |
| One table | Each row is one customer and one purchase. Splitting it would add joins without removing real duplication |

## Loading and reconciliation

Loading runs in one transaction: empty the table, insert, verify, commit. If verification fails, the previous data stays. Verification compares **every cell** with the cleaned CSV and runs [`sql/validation_queries.sql`](../sql/validation_queries.sql).

## Performance

Execution plans and timings from [`sql/performance_analysis.sql`](../sql/performance_analysis.sql):

| Test | Index | Plan | Data pages read | Execution time |
|---|---|---|---:|---:|
| Purchase value by category, 3,900 rows | None | Sequential scan | 77 | 1.4 ms |
| Same query | On `category` | Sequential scan; index ignored | 77 | 1.0 ms |
| One state, 3,900 rows | None | Sequential scan | 77 | 0.4 ms |
| Same query | On `location` | Bitmap index scan | 44 | 0.3 ms |
| One state, 390,000 rows | None | Sequential scan | 7,680 | 66.8 ms |
| Same query | On `location` | Bitmap index scan | 4,101 | 31.1 ms |

These are single runs, so small timing differences are noise. The 390,000-row table repeats the same rows 100 times, for timing only.

**Decision: keep only the primary key.** The ten business queries mostly read the whole table, so an index does not help them. An index helps when a query needs a small share of a large table. Reconsider this if the data grows and filtered queries become slow.
