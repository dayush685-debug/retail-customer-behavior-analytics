# Retail Customer Behavior Analytics

An end-to-end analytics project that turns one raw file of 3,900 customer purchases into a validated PostgreSQL database, a two-page Power BI dashboard and tested business recommendations.

> **The data is very probably synthetic.** This project demonstrates a method. The results do not describe real customers.

![Executive Overview page of the Power BI dashboard](screenshots/executive_overview.png)

## Results

- **No customer group clearly spends more.** The average purchase is $59.76, and none of 12 groupings (such as age, gender and category) shows a clear difference after correcting for multiple tests.
- **Discounts show no sign of larger purchases.** They apply to 43.0% of purchases. Among men, the only group receiving them, discounted purchases average $0.70 less (95% interval: $2.59 less to $1.19 more).
- **No woman has a subscription or a discount.** That is 0 of 1,248 women, so eligibility rules and data capture need checking first.
- **Clothing leads because it has more products.** It brings 44.7% of revenue, but sales per product are similar in every category.

Read more in the [project report](reports/project_report.md) ([PDF](reports/project_report.pdf)), the [leadership presentation](reports/presentation.pdf) or the [business insights](reports/business_insights.md).

## Business problem

A retail company wants to increase revenue, improve engagement and use discounts better, but has no shared, reliable view of its customers. This project answers ten business questions and separates what the data shows from what still needs a test. See [business understanding](docs/business_understanding.md).

## How it works

```mermaid
flowchart LR
    A[Raw CSV] --> B[Python<br>clean and add features]
    B --> C[(PostgreSQL)]
    C --> D[SQL analysis]
    C --> E[Power BI dashboard]
    C --> F[Statistical tests]
    D --> G[Report and presentation]
    E --> G
    F --> G
```

| Stage | Tools | Check |
|---|---|---|
| Clean and add features | Python, pandas | 26 quality checks pass |
| Store | PostgreSQL, SQLAlchemy | Every cell compared with the cleaned file |
| Analyze | SQL (CTEs, window functions) | Database tests |
| Visualize | Power BI, DAX | 1,727 values match separate SQL calculations |
| Test differences | NumPy permutation tests | Adjusted for multiple testing |

The project has 60 automated tests.

## Dataset

The file has 3,900 rows and 18 columns, with one recorded purchase per customer. It comes from a [public GitHub repository](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI) and matches the description of a synthetic [Kaggle dataset](https://www.kaggle.com/datasets/iamsouravbanerjee/customer-shopping-trends-dataset).

**The data file is not included here** because the right to redistribute it is not verified. The setup steps download it from its source, and the pipeline stops if its checksum differs.

## Setup

You need Python 3.13 and a PostgreSQL server. Version 18 was used here. Power BI Desktop is needed only for the dashboard. The commands are for Windows PowerShell, run from the project folder.

**1. Install the packages**

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**2. Download the data**

```powershell
New-Item -ItemType Directory -Force data\raw | Out-Null
Invoke-WebRequest -UseBasicParsing -OutFile data\raw\customershoppingbehavior.csv -Uri https://raw.githubusercontent.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI/c84947aa1b11942af00c8fce36ccd4c3e2c07f9c/customer_shopping_behavior.csv
```

**3. Clean the data**

```powershell
.venv\Scripts\python src\run_pipeline.py
```

**4. Set up the database**

Copy `.env.example` to `.env`, set the port of your server and choose two passwords. Then create the roles and database, using your PostgreSQL administrator password:

```powershell
$env:DB_ADMIN_PASSWORD = "<your postgres password>"
.venv\Scripts\python scripts\create_database.py
Remove-Item Env:DB_ADMIN_PASSWORD
.venv\Scripts\python src\load_to_postgres.py
```

The script stops if the roles or database already exist. `scripts\local_postgres.ps1` works only with the author's local server folder.

**5. Run the analysis and tests**

```powershell
.venv\Scripts\python src\run_sql_analysis.py
.venv\Scripts\python src\insight_statistics.py
.venv\Scripts\python -m pytest
```

To rebuild the report PDF, run `.venv\Scripts\python scripts\build_report_pdf.py` (needs Edge or Chrome).

**6. Open the dashboard**

Open `powerbi\retail_customer_dashboard.pbip` in Power BI Desktop, select **Refresh** and sign in as `retail_reader`. The [dashboard guide](docs/dashboard_guide.md) has the details. The dashboard expects the server on port 5433, so change the data source settings if yours differs.

## Dashboard

The Customer Behavior page shows who buys and on what terms. Filters for subscription, gender, category and shipping apply to both pages.

![Customer Behavior page of the Power BI dashboard](screenshots/customer_behavior.png)

## Project structure

| Folder | Contents |
|---|---|
| `src/` | Cleaning, features, validation, loading, analysis and statistics |
| `sql/` | Table definition, business queries, validation and performance tests |
| `powerbi/` | Dashboard saved as text, so Git can track changes |
| `notebooks/` | Data exploration |
| `tests/` | Automated tests |
| `scripts/` | Database setup, dashboard export and report PDF |
| `docs/` | Guides to the [database](docs/database_guide.md), [SQL queries](docs/sql_query_guide.md) and [dashboard](docs/dashboard_guide.md) |
| `reports/` | Report, presentation and generated results |

## Limitations

- **One purchase per customer, with no dates or costs.** Growth, retention, lifetime value and profit cannot be measured.
- **Links are not causes.** The data cannot show whether discounts or subscriptions change behavior.
- **"No clear difference" does not mean equal.** Small differences may exist that this data cannot detect.
- **"Loyal" is a proxy** based on a count of previous purchases.

## Next steps

1. Add dated transactions to measure retention and lifetime value.
2. Add costs and list prices to report profit.
3. Test discounts with a random control group.
4. Refresh the pipeline on a schedule and alert when a check fails.

## License

The code and documentation use the [MIT License](LICENSE). The license does not cover the dataset, which belongs to its original owner.
