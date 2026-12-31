# Business Insights and Recommendations

> **Read this first.** The data is very probably synthetic. This report shows how the analysis would guide leadership; it is not evidence about real customers. It covers one recorded purchase per customer, so it cannot show growth, retention, profit or cause and effect.

## Executive summary

**Average spend is almost the same for every customer group, so revenue here depends on how many purchases are made and not on who makes them.** Across 12 groupings, including age, gender, category, shipping and subscription, none shows a clear difference in average purchase once we correct for testing many groups.

Three points matter for decisions:

1. **Discounts reach 43% of purchases with no sign of larger baskets.** Among men, the only group receiving them, discounted purchases average $0.70 less than undiscounted ones, a gap small enough to be chance.
2. **No woman has a subscription or a discount.** Women are 32% of customers. This is either a gap in the offer or an error in the data, and should be settled first.
3. **The biggest questions cannot be answered yet.** Lifetime value, retention and profit all need data the company has not supplied.

**Recommended first steps:** check why women are missing from both programs, start collecting dated transactions, and test discounts in a controlled experiment before changing them.

## Answers to the business questions

Figures come from the [SQL results](sql_analysis_results.md) and [statistical checks](insight_statistics.md).

### 1. Which categories generate the most revenue?

Clothing brings $104,264 (44.7%) and Accessories $74,200 (31.8%), followed by Footwear (15.5%) and Outerwear (7.9%).

This mostly reflects range size. Clothing has 11 products and Outerwear has 2, yet sales per product are similar everywhere:

| Category | Products | Sales | Sales per product |
|---|---:|---:|---:|
| Clothing | 11 | 1,737 | 157.9 |
| Accessories | 8 | 1,240 | 155.0 |
| Footwear | 4 | 599 | 149.8 |
| Outerwear | 2 | 324 | 162.0 |

Clothing is the largest category, but its products do not sell better than others.

### 2. Which demographics spend more?

None clearly. Women average $60.25 and men $59.54. Age groups range from $59.07 to $60.45. Men bring 67.7% of revenue because they are 68% of customers.

### 3. Does subscription status correlate with spending?

Not detectably. In the fairest available comparison, discounted men only, subscribers average $0.57 more, with a 95% interval from -$1.78 to $2.92.

Subscribers are slightly more often repeat buyers (91.0% against 88.0% in the same comparison). The evidence is borderline (p = 0.054), and we do not know which came first.

### 4. Which products have high discount dependency?

Hat (50.0%), Sneakers (49.7%) and Coat (49.1%) have the highest discounted share, against 43.0% overall. Among men only, Hat leads at 75.5% against 63.2%. The variation between products could still be chance (p = 0.087), so this is a list to investigate and not proof of dependency.

### 5. Which shipping types go with higher purchase amounts?

None clearly. Averages run from $58.46 (Standard) to $60.73 (2-Day Shipping). Express is $2.01 above Standard, with an interval from -$0.60 to $4.63.

### 6. What payment preferences dominate?

None. PayPal leads with 17.4% of purchases and Bank Transfer is last with 15.7%. Customers use all six methods almost equally.

### 7. What does purchase frequency reveal?

Customers are spread across every frequency, from weekly to yearly, and average spend stays between $58.97 and $60.17. If the labels are accurate, a weekly customer would be worth far more per year than a yearly one, but the data does not record those purchases.

### 8. Which customer segments have the highest average purchase?

Returning customers average $60.93, Loyal $59.54 and New $58.47. The differences are within chance. Loyal holds 79.9% of customers, so it is too broad to target.

### 9. Which areas deserve further investigation?

- **Season** is the strongest candidate: Fall averages $61.56 and Summer $58.41. It falls short of a clear result after correction (adjusted p = 0.098) and needs data from several years.
- **Missing women** in subscriptions and discounts.
- **Repeat buying among subscribers**, using dates to see which came first.

## Recommendations

### 1. Find out why no women hold subscriptions or receive discounts

- **Evidence:** 0 of 1,248 women, against 1,053 subscribers and 1,677 discounted purchases among 2,652 men.
- **Interpretation:** A split this complete suggests an eligibility rule, a recording error or a synthetic data artifact, not customer choice.
- **Action:** Review eligibility rules and data capture. If the offer excludes women, open it to them in a pilot.
- **Expected benefit:** Access to a group that already spends as much per purchase as men.
- **KPI:** Subscription rate by gender.
- **Risk:** If it is a data error, results about both programs are unreliable.
- **Data needed:** Eligibility rules, offers shown and sign-up records.

### 2. Collect dated transactions and costs

- **Evidence:** One purchase per customer, with no dates, costs or list prices.
- **Interpretation:** The company cannot currently measure retention, lifetime value or profit.
- **Action:** Record every order with a timestamp, quantity, list price, discount, unit cost and returns.
- **Expected benefit:** Makes every other recommendation measurable.
- **KPI:** Share of orders captured with complete fields.
- **Risk:** Needs engineering time and privacy controls.
- **Data needed:** As listed in the action.

### 3. Test discounts before changing them

- **Evidence:** Discounted purchases bring $99,411 (42.7% of revenue). Among men they average $0.70 less, with an interval from -$2.59 to $1.19.
- **Interpretation:** Nothing suggests discounts raise basket size. They may still attract purchases that would not otherwise happen, which this data cannot show.
- **Action:** Randomly offer or withhold discounts, starting with Hat, Sneakers and Coat.
- **Expected benefit:** Shows whether some discounts can be reduced without losing sales.
- **KPI:** Margin per customer offered, plus conversion rate.
- **Risk:** Some sales may be lost during the test. Detecting a $2 change in average purchase needs about 2,202 customers per group.
- **Data needed:** List price, discount size, margin and visits without a purchase.

### 4. Redefine the loyalty tiers

- **Evidence:** Loyal covers 79.9% of customers. Those with 41 to 50 previous purchases are 19.6% (765 customers).
- **Interpretation:** A tier that includes almost everyone cannot guide special treatment.
- **Action:** Trial a top tier above 40 previous purchases, and set the final threshold once dates are available.
- **Expected benefit:** A loyalty budget focused on about a fifth of customers.
- **KPI:** Repeat purchase rate within 90 days, by tier.
- **Risk:** The top tier does not spend clearly more per purchase ($60.90), so its value rests on frequency, which is not yet measured.
- **Data needed:** Purchase dates and reward costs.

### 5. Market categories through cross-selling

- **Evidence:** Clothing and Accessories bring 76.6% of revenue, but sales per product are similar in every category.
- **Interpretation:** Large categories offer reach, not better-selling products.
- **Action:** Test Accessories suggestions at checkout for Clothing buyers.
- **Expected benefit:** More items per order, since average spend differs little by customer type.
- **KPI:** Items per order and attachment rate.
- **Risk:** One item per customer is recorded, so no existing cross-buying pattern supports this idea.
- **Data needed:** Full baskets.

### 6. Do not promote Express shipping to raise spending

- **Evidence:** The Express and Standard gap is not clear (-$0.60 to $4.63).
- **Interpretation:** Customers choose their shipping, so even a clear gap would not prove that Express increases spending.
- **Action:** Keep the current options and compare their costs first.
- **Expected benefit:** Avoids spending on an unsupported idea.
- **KPI:** Shipping cost as a share of order value.
- **Risk:** A real but small effect may be missed.
- **Data needed:** Shipping cost, fee charged and delivery time.

### 7. Do not cut products based on these ratings or sales

- **Evidence:** Average ratings run from 3.62 to 3.86, and the differences are within chance (p = 0.668). Sales run from 124 to 171 per product.
- **Interpretation:** No product stands out as a clear failure.
- **Action:** Keep the range and add profit and return data before any review.
- **Expected benefit:** Avoids removing products for random reasons.
- **KPI:** Margin and return rate per product.
- **Risk:** Weak products stay longer.
- **Data needed:** Unit cost, returns and stock levels.

## Priority matrix

Scores run from 1 (low) to 3 (high) and are the analyst's judgment, not measurements. Confidence means how sure we are that the action is right, given the evidence. Priority is the three scores multiplied.

| Rank | Recommendation | Impact | Feasibility | Confidence | Priority |
|---:|---|---:|---:|---:|---:|
| 1 | Investigate missing women | 3 | 3 | 3 | 27 |
| 2 | Collect dated transactions and costs | 3 | 2 | 3 | 18 |
| 3 | Test discounts | 3 | 2 | 2 | 12 |
| 3 | Redefine loyalty tiers | 2 | 3 | 2 | 12 |
| 5 | Do not cut products on current evidence | 1 | 3 | 3 | 9 |
| 5 | Do not promote Express for spending | 1 | 3 | 3 | 9 |
| 7 | Test cross-selling | 2 | 2 | 1 | 4 |

## How sure are we?

| Statement | Type |
|---|---|
| Clothing brings 44.7% of recorded revenue | Observed |
| No woman has a subscription or a discount | Observed |
| Average spend does not clearly differ between groups | Tested: a small difference is still possible |
| Loyal customers are more loyal | Proxy only: a purchase count, not measured retention |
| Discounts increase or reduce revenue | Unsupported: needs an experiment |
| Subscriptions make customers buy again | Unsupported: needs dates and a fair comparison |

"No clear difference" does not mean "exactly equal". It means this data cannot separate the difference from chance.
