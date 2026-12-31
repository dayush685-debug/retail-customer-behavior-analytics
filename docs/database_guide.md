# Database Guide

## Setup

This project uses its own PostgreSQL 18.7 server in `C:\RetailIQ-PostgreSQL`, on port 5433 and reachable only from this computer. It is separate from the older version 17 and 19 folders.

```powershell
# Start the server (needed after each restart of the computer)
powershell -ExecutionPolicy Bypass -File scripts\local_postgres.ps1 start

# First time only, on an empty server, after filling in .env
.venv\Scripts\python scripts\create_database.py

# Load the data, run the analysis and run all tests
.venv\Scripts\python src\load_to_postgres.py
.venv\Scripts\python src\run_sql_analysis.py
.venv\Scripts\python -m pytest
```

**pgAdmin:** register a server with host `localhost`, port `5433`, database `customer_behavior` and user `retail_reader`. The password is `DB_READER_PASSWORD` in `.env`.

## Credentials

Passwords were generated randomly and exist only in `.env` and `.env.admin`, which Git ignores. A connection string has this form:

```text
postgresql+psycopg://user:password@host:port/database
```

The code builds it with SQLAlchemy's `URL.create`, which handles special characters in passwords.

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

`EXPLAIN` shows the plan PostgreSQL would choose. `EXPLAIN ANALYZE` also runs the query and reports real timings. Results from [`sql/performance_analysis.sql`](../sql/performance_analysis.sql):

| Test | Index | Plan | Data pages read | Execution time |
|---|---|---|---:|---:|
| Revenue by category, 3,900 rows | None | Sequential scan | 77 | 1.4 ms |
| Same query | On `category` | Sequential scan; index ignored | 77 | 1.0 ms |
| One state, 3,900 rows | None | Sequential scan | 77 | 0.4 ms |
| Same query | On `location` | Bitmap index scan | 44 | 0.3 ms |
| One state, 390,000 rows | None | Sequential scan | 7,680 | 66.8 ms |
| Same query | On `location` | Bitmap index scan | 4,101 | 31.1 ms |

These are single runs, so small timing differences are noise. The 390,000-row table repeats the same rows 100 times, for timing only.

**Decision: keep only the primary key.** The ten business queries mostly read the whole table, so an index does not help them. An index helps when a query needs a small share of a large table. Reconsider this if the data grows and filtered queries become slow.

Other practices used: name only the needed columns instead of `SELECT *`, filter before grouping, and calculate several measures in one scan.

## Other databases

| Database | Driver | Default port | Example URL prefix |
|---|---|---:|---|
| PostgreSQL | psycopg | 5432 | `postgresql+psycopg://` |
| MySQL | PyMySQL | 3306 | `mysql+pymysql://` |
| SQL Server | pyodbc | 1433 | `mssql+pyodbc://` |

`FILTER` and `STRING_AGG(DISTINCT ... ORDER BY ...)` are not portable to all of these and would need rewriting.
