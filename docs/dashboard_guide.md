# Dashboard Guide

## Open the dashboard

1. Start PostgreSQL: `powershell -ExecutionPolicy Bypass -File scripts\local_postgres.ps1 start`
2. Open `powerbi\retail_customer_dashboard.pbip` in Power BI Desktop.
3. Select **Refresh**. When asked for credentials, choose **Database** and enter `retail_reader` with the `DB_READER_PASSWORD` value from `.env`.
4. If Power BI warns that the connection is not encrypted, select **OK**. The server accepts connections only from this computer.

The dashboard is saved as a Power BI Project (`.pbip`), which stores the model and report as text so that Git can show what changed. To share a single file, use **File > Save as** and choose `.pbix`. A `.pbix` file contains the data, so do not publish it until redistribution rights are confirmed.

## Pages

| Page | Contents |
|---|---|
| Executive Overview | Recorded purchase value, customers, average purchase, average rating; subscription status; purchase value and average purchase by category |
| Customer Behavior | Subscription, discount and express shares, repeat buyers; purchase value and average purchase by age; gender, discount use, shipping, payment and frequency |

The Subscription status, Gender, Category and Shipping type slicers are synchronized across both pages.

## Data model

The model has one table, `customer`, loaded in Import mode. This is sufficient because each row is one customer and one purchase; separate dimension tables would only repeat the same rows.

With real transaction history, a star schema would be the right design: a `fact_sales` table with one row per order line, linked to `dim_customer`, `dim_product`, `dim_date` and `dim_shipping`.

Power Query adds a few display columns. Two set the order of age groups and segments, `purchase_interval` combines labels with the same meaning, and `subscriber_type` and `discount_type` give readable chart labels.

## Measures

| Measure | Definition |
|---|---|
| Recorded Purchase Value | `SUM(customer[purchase_amount])` |
| Customer Count | `DISTINCTCOUNT(customer[customer_id])` |
| Average Purchase Amount | `AVERAGE(customer[purchase_amount])` |
| Average Review Rating | `AVERAGE(customer[review_rating])` |
| Purchase Value Share % | Group purchase value divided by the value currently selected |
| Subscription Customer Count | Customers with a subscription |
| Subscription % | Subscribers divided by all customers |
| Discounted Purchase % | Discounted purchases divided by all purchases |
| Express Shipping % | Express purchases divided by all purchases |
| Repeat Buyer Count | Customers with more than five previous purchases |

Recorded Purchase Value is not named revenue because the snapshot holds one purchase per customer and covers no defined period. There is no separate measure for the number of purchases, because it always equals Customer Count.

Filtered measures use `KEEPFILTERS`, so a slicer is respected instead of replaced. For example, Subscription Customer Count is blank when the slicer is set to "No". Percentages use `COALESCE`, so a group with customers but no subscribers shows 0.0%, while a selection with no customers stays blank.

## Reading it correctly

- Purchase value follows group size. Compare it with the average purchase chart beside it before calling a group valuable.
- All subscribers are discounted men, so selecting Female with a subscription returns no customers. This follows the order of the rows in the file and is not customer behavior. See the [data dictionary](data_dictionary.md#evidence-that-the-data-is-generated).
- Purchase frequency is what the label says, not a measured gap between orders.

## Validation

With the dashboard open and refreshed:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\export_dax_results.ps1 -AdomdPath <path to Microsoft.AnalysisServices.AdomdClient.dll>
.venv\Scripts\python src\compare_dax_to_sql.py
```

This compares every measure with a separate SQL calculation, in total and by nine breakdowns, under six slicer combinations. The result is saved to `reports/dax_validation.md`.
