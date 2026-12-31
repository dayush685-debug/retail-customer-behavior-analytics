# Business Understanding

## Problem statement

A retail company wants to increase revenue, improve customer engagement and use discounts more effectively, but does not have a shared, reliable view of who buys what and on which terms. This project turns one snapshot of customer purchases into validated metrics that leaders can use to decide where to focus and what to test next.

**Central question:** How can the company use customer shopping data to identify purchasing patterns, understand preferences, improve engagement, refine pricing and promotions, and support long-term loyalty?

> **Data notice.** The dataset is very probably synthetic (see the [Phase 0 report](../reports/phase_0_discovery_report.md)). Results demonstrate an analytics method and are not evidence about real customers.

## Objectives and stakeholders

| Stakeholder | Decision to support | What this project provides |
|---|---|---|
| Executive leadership | Where to focus investment | Headline metrics and prioritized recommendations |
| Marketing | Which groups to target | Revenue and sales by age group, gender and category |
| Merchandising | Which products to feature | Top products by sales, rating and discount rate |
| Pricing and promotions | Whether discounts deserve testing | Discount rate and spend comparison |
| Subscription team | How to define a growth test | Subscriber profile and fair comparison groups |
| Operations | Which delivery options matter | Shipping mix and average purchase |

## Metrics

| Metric | Definition | Type |
|---|---|---|
| Revenue | `SUM(purchase_amount)` | Observed |
| Sales | `COUNT(customer_id)`, recorded purchases | Observed |
| Customer Count | `COUNT(DISTINCT customer_id)` | Observed |
| Average Purchase Amount | `AVG(purchase_amount)` | Derived |
| Average Review Rating | `AVG(review_rating)`, including 37 imputed values | Derived |
| Subscription, discount and express shares | Matching customers / all customers | Derived |
| Age group | Quartiles of customer age | Derived |
| Customer segment | Bands of `previous_purchases` | Proxy for loyalty |
| Purchase frequency days | Typical interval for each label | Proxy for actual gaps |

Sales and Customer Count are equal here because each customer has one row.

## Question-to-metric mapping

| # | Business question | Metric | Grouped by | Main limitation |
|---:|---|---|---|---|
| 1 | How is revenue split by gender? | Revenue | Gender | There are over twice as many men, so compare averages too |
| 2 | Which discounted customers still spend at or above average? | Purchase amount against the overall average | Customer | Pre-discount price is unknown |
| 3 | Which products are rated highest? | Average rating | Product | Differences are small; 37 ratings are imputed |
| 4 | Does spend differ between Express and Standard shipping? | Average purchase | Shipping type | Association only |
| 5 | Do subscribers spend differently? | Customers, average spend, revenue | Subscription | All subscribers are discounted men |
| 6 | Which products rely most on discounts? | Discounted share of sales | Product | Only men received discounts |
| 7 | How large is each customer segment? | Customers | Segment | A count is not measured loyalty |
| 8 | What sells most in each category? | Sales rank | Category and product | One purchase per customer |
| 9 | Are repeat buyers (more than 5) subscribers? | Customers | Subscription | Purchase timing is unknown |
| 10 | How does revenue vary by age? | Revenue | Age group | Group sizes differ slightly |

## Assumptions

- Each row is one customer's latest recorded purchase, and amounts are in US dollars.
- `previous_purchases` excludes the current purchase. This comes from the probable source, not the supplied file.
- "Bi-Weekly" means every two weeks.
- `purchase_amount` is what the customer paid. The data does not say whether it is before or after any discount.

## Unsupported questions

| Question | Why it cannot be answered | Data to collect |
|---|---|---|
| What is customer lifetime value? | Past purchase amounts are missing | Full order history with amounts |
| What is the retention or churn rate? | No dates | Order timestamps and customer start date |
| Do discounts increase revenue? | No comparable untreated group or original price | Randomized discount test, list price, margin |
| Does subscribing increase spend? | No before-and-after data; groups are not comparable | Subscription start date and later orders |
| Is revenue growing? | One snapshot | Dated transactions |
| Which products are most profitable? | No cost data | Unit cost, returns and shipping cost |

## Scope

**In scope:** data cleaning, validation, SQL analysis, a two-page dashboard, and recommendations stated as evidence-based hypotheses.

**Out of scope:** forecasting, lifetime value, churn modeling, causal claims, profitability, and any use of these results for real business decisions.
