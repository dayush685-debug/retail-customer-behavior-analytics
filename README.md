# RetailIQ — Retail Customer Behavior & Revenue Intelligence Platform

An analysis of 3,900 recorded retail purchases with Python, PostgreSQL, SQL and Power BI, from raw file to tested recommendations.

**Main result: do not target any customer group on this evidence.** Average purchase does not clearly differ in any of the 12 groupings tested. The file also shows strong signs of being generated, so the results demonstrate a method and do not describe real customers.

![Difference between each group's average purchase and that of all other customers, with 95% intervals](reports/figures/spend_differences.png)

## Business problem

The scenario is a retailer that must decide which customers, products and offers deserve attention. That needs agreed metrics and a test of whether differences between groups are real.

## Analytical objectives

1. Compare average purchase across customer groups.
2. Find which categories account for the most recorded purchase value, and why.
3. Check whether discounted purchases are larger and whether subscribers spend more.
4. Assess whether the loyalty segment identifies loyal customers.
5. Establish what the data can and cannot support.

## Dataset

Each of the 3,900 rows is one customer and one recorded purchase, with 18 columns covering customer, product, price, rating, shipping, payment, discount and subscription. The [data dictionary](docs/data_dictionary.md) defines every column and metric.

**Recorded purchase value** is the sum of these purchases. It is not company revenue, because the file covers no defined period and holds no amounts for earlier purchases.

**Dataset limitations**

- There are no order dates, costs or list prices.
- Subscribers, discounts and men each fill the first rows of the file without exception, and numeric values are evenly spread. Both point to generated data.
- 37 ratings are missing.

## Technology and architecture

Python 3.13 (pandas, NumPy, Matplotlib, seaborn, SQLAlchemy, pytest), PostgreSQL 18, and Power BI Desktop with DAX.

```mermaid
flowchart LR
    A[Raw CSV] --> B[Clean and validate]
    B --> C[(PostgreSQL)]
    C --> D[SQL analysis]
    C --> E[Power BI dashboard]
    B --> F[Statistical tests]
```

| Folder | Contents |
|---|---|
| `src/` | Pipeline, database loading, SQL runner, statistics and figures |
| `sql/` | Schema, business queries, data checks and an index experiment |
| `notebooks/` | [Data assessment and exploratory analysis](notebooks/customer_behavior_analysis.ipynb) |
| `powerbi/` | Dashboard as a text-based Power BI project |
| `screenshots/` | Captures of the two dashboard pages |
| `tests/` | Tests for cleaning, database, statistics and figures |
| `reports/` | [Report](reports/project_report.md) ([PDF](reports/project_report.pdf)), [presentation](reports/presentation.pdf), figures and generated results |
| `docs/` | [Data dictionary](docs/data_dictionary.md), [methodology](docs/methodology.md), [architecture](docs/architecture.md) and [dashboard guide](docs/dashboard_guide.md) |
| `scripts/` | Database setup, DAX export and report PDF |

## Workflow

**Python.** The pipeline fills 37 missing ratings with the category median and flags them, drops one duplicate column, and adds age group, purchase interval and customer segment. It runs 26 checks and writes nothing if one fails.

**PostgreSQL.** One table with constraints on every column. Loading runs in one transaction that compares every cell with the cleaned file. Analysis and Power BI use a read-only role.

**SQL.** Ten business questions and five supporting queries, using window functions, common table expressions and filtered aggregates. Tests compare each query with a separate pandas calculation. See the [results](reports/sql_analysis_results.md).

**Statistics.** Permutation tests with Holm's adjustment check whether group differences exceed chance. See the [results](reports/insight_statistics.md).

**Power BI.** Two pages with four synchronized filters. All 1,570 measure values compared with SQL match, across 60 filter and breakdown combinations.

![Executive Overview page](screenshots/executive_overview.png)

![Customer Behavior page](screenshots/customer_behavior.png)

## Key findings

- **Spend is similar everywhere.** The average purchase is $59.76. Season comes closest to a difference (Fall $61.56, Summer $58.41) but does not hold after adjusting for 12 tests (p = 0.098).
- **Program data follows file order.** Subscribers are customer IDs 1 to 1,053 and discounts 1 to 1,677. No woman has either because women are the last rows in the file, so this is not a finding about customers.
- **Discounted purchases are not larger.** Among men, they average $0.70 less than others (95% interval: $2.59 less to $1.19 more). The effect on the number of purchases is unknown.
- **Clothing leads on range.** It brings 44.7% of recorded purchase value with 11 of 25 products. Purchases per product are similar in every category.
- **"Loyal" does not identify loyal customers.** It covers 79.9% of them, almost exactly what its cut-off gives when purchase counts are spread evenly.

## Recommendations

1. **Trace how the gender, discount and subscription fields are filled** before using any program result.
2. **Record dated orders with items, costs and list prices.** Retention, lifetime value and profit cannot be measured without them.
3. **Test discounts with a random control group,** judged on margin and conversion.
4. **Redefine loyalty** using recency and repeat orders.

The [project report](reports/project_report.md#6-recommendations) gives the evidence, risk, KPI and data needed for each.

## Installation

You need Python 3.13 and a PostgreSQL server (built on version 18). Power BI Desktop is needed only for the dashboard. Commands are for Windows PowerShell, from the project folder.

**1. Install packages**

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**2. Download the data**

```powershell
New-Item -ItemType Directory -Force data\raw | Out-Null
Invoke-WebRequest -UseBasicParsing -OutFile data\raw\customershoppingbehavior.csv -Uri https://raw.githubusercontent.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI/c84947aa1b11942af00c8fce36ccd4c3e2c07f9c/customer_shopping_behavior.csv
```

**3. Create the database**

Copy `.env.example` to `.env`, set your server's port and choose two passwords. The script stops if the roles or database already exist.

```powershell
$env:DB_ADMIN_PASSWORD = "<your postgres password>"
.venv\Scripts\python scripts\create_database.py
Remove-Item Env:DB_ADMIN_PASSWORD
```

## Execution

**1. Clean the data and run the statistics** (no database needed)

```powershell
.venv\Scripts\python src\run_pipeline.py
.venv\Scripts\python src\insight_statistics.py
.venv\Scripts\python src\make_figures.py
```

**2. Load the data, run the SQL analysis and test**

```powershell
.venv\Scripts\python src\load_to_postgres.py
.venv\Scripts\python src\run_sql_analysis.py
.venv\Scripts\python -m pytest
```

Database tests are skipped if the server is not reachable. To rebuild the report PDF, run `scripts\build_report_pdf.py` (needs Edge or Chrome).

**3. Open the dashboard**

Open `powerbi\retail_customer_dashboard.pbip`, select **Refresh** and sign in as `retail_reader`. The connection uses port 5433; change it in the data source settings if yours differs. See the [dashboard guide](docs/dashboard_guide.md).

## Data provenance and licensing

The file comes from a [public GitHub repository](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI) and matches the description of a synthetic [Kaggle dataset](https://www.kaggle.com/datasets/iamsouravbanerjee/customer-shopping-trends-dataset). It is not included here because the right to redistribute it is unverified.

Code and documentation use the [MIT License](LICENSE). It does not cover the dataset.

## Limitations

- The data is very probably generated, so no result should be applied to a real business.
- One purchase per customer rules out baskets, trends and retention.
- Every comparison is observational and says nothing about cause.
- "No clear difference" does not mean equal. Between men and women, for example, only a gap of about $2.28 or more would be found reliably.

## Future improvements

- Dated order history, which would allow cohort retention, lifetime value and a star schema.
- Fixed age bands instead of quartiles, so that groups stay stable when data changes.
- Automated test runs on each change. The dataset is not in the repository, so tests that need it would require a download step.
