# Retail Customer Behavior Analytics

Which customers, products and offers should a retailer focus on? This project works through that question from a raw file of 3,900 purchases to a tested recommendation, using Python, PostgreSQL, SQL and Power BI.

**The answer: do not target any customer group on this evidence.** Average purchase does not clearly differ by age, gender, category or any of the 12 groupings tested. The file also shows strong signs of being generated, so the results demonstrate a method and do not describe real customers.

![Difference between each group's average purchase and that of all other customers, with 95% intervals](reports/figures/spend_differences.png)

## Key findings

- **Spend is similar everywhere.** The average purchase is $59.76. Season comes closest to a difference (Fall $61.56, Summer $58.41) but does not hold after adjusting for 12 tests (p = 0.098).
- **Program data follows file order.** Subscribers are customer IDs 1 to 1,053, discounts 1 to 1,677 and men 1 to 2,652, without exception. No woman has a subscription or discount because women are the last rows in the file, so this is not a finding about customers.
- **Discounted purchases are not larger.** Among men, they average $0.70 less than others (95% interval: $2.59 less to $1.19 more). The effect on the number of sales is unknown.
- **Clothing leads on range.** It brings 44.7% of revenue with 11 of 25 products. Sales per product are similar in every category.
- **"Loyal" does not identify loyal customers.** It covers 79.9% of them, almost exactly what its cut-off gives when purchase counts are spread evenly.

## Recommendations

1. **Trace how the gender, discount and subscription fields are filled** before using any program result.
2. **Record dated orders with items, costs and list prices.** Retention, lifetime value and profit cannot be measured without them.
3. **Test discounts with a random control group,** judged on margin and conversion.
4. **Redefine loyalty** using recency and repeat orders.

The [project report](reports/project_report.md) ([PDF](reports/project_report.pdf)) has the evidence and reasoning. There is also a [leadership presentation](reports/presentation.pdf).

## Data

The file has 3,900 rows and 18 columns, with one recorded purchase per customer and no dates or costs. It comes from a [public GitHub repository](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI) and matches the description of a synthetic [Kaggle dataset](https://www.kaggle.com/datasets/iamsouravbanerjee/customer-shopping-trends-dataset).

The data is not included here because the right to redistribute it is unverified. Setup downloads it from its source. [Data and metrics](docs/data_and_metrics.md) covers columns, definitions and assumptions.

## Method

```mermaid
flowchart LR
    A[Raw CSV] --> B[Clean and validate]
    B --> C[(PostgreSQL)]
    C --> D[SQL analysis]
    C --> E[Power BI dashboard]
    B --> F[Statistical tests]
```

| Step | Check |
|---|---|
| Fill 37 missing ratings with the category median, flag them, and drop one duplicate column | 26 quality and reconciliation checks; the pipeline writes nothing if one fails |
| Load PostgreSQL in one transaction | Every cell compared with the cleaned file |
| Answer ten business questions in SQL | Compared with separate pandas calculations |
| Build the dashboard | 1,727 DAX values match SQL across 60 filter and breakdown combinations |
| Test group differences | Permutation tests with Holm's adjustment |

## Dashboard

Revenue sits beside average purchase, so large groups are not mistaken for high-spending ones.

![Executive Overview page](screenshots/executive_overview.png)

![Customer Behavior page](screenshots/customer_behavior.png)

## Setup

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

**3. Clean the data and run the statistics** (no database needed)

```powershell
.venv\Scripts\python src\run_pipeline.py
.venv\Scripts\python src\insight_statistics.py
.venv\Scripts\python src\make_figures.py
```

**4. Create the database**

Copy `.env.example` to `.env`, set your server's port and choose two passwords. The script stops if the roles or database already exist.

```powershell
$env:DB_ADMIN_PASSWORD = "<your postgres password>"
.venv\Scripts\python scripts\create_database.py
Remove-Item Env:DB_ADMIN_PASSWORD
```

**5. Load the data, run the SQL analysis and test**

```powershell
.venv\Scripts\python src\load_to_postgres.py
.venv\Scripts\python src\run_sql_analysis.py
.venv\Scripts\python -m pytest
```

Database tests are skipped if the server is not reachable. To rebuild the report PDF, run `scripts\build_report_pdf.py` (needs Edge or Chrome).

**6. Open the dashboard**

Open `powerbi\retail_customer_dashboard.pbip`, select **Refresh** and sign in as `retail_reader`. The connection uses port 5433; change it in the data source settings if yours differs. See the [dashboard guide](docs/dashboard_guide.md).

## Structure

| Folder | Contents |
|---|---|
| `src/` | Pipeline, database loading, SQL runner, statistics and figures |
| `sql/` | Schema, business queries, data checks and an index experiment |
| `notebooks/` | Data profile and the reasons behind cleaning decisions |
| `powerbi/` | Dashboard as a text-based Power BI project |
| `tests/` | Tests for cleaning, database, statistics and figures |
| `reports/` | Report, presentation, figures and generated results |
| `docs/` | [Data and metrics](docs/data_and_metrics.md), [database](docs/database_guide.md), [SQL](docs/sql_query_guide.md) and [dashboard](docs/dashboard_guide.md) guides |
| `scripts/` | Database setup, DAX export and report PDF |

## Limitations and next steps

- The data is very probably generated, so no result should be applied to a real business.
- One purchase per customer rules out baskets, trends and retention.
- Every comparison is observational and says nothing about cause.
- "No clear difference" does not mean equal. Between men and women, for example, only a gap of about $2.28 or more would be found reliably.

With dated order history, the next steps would be cohort retention, lifetime value and a star schema.

## License

Code and documentation use the [MIT License](LICENSE). It does not cover the dataset.
