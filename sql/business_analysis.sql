-- Business analysis queries for PostgreSQL.
-- purchase_value = SUM(purchase_amount); purchases = COUNT(customer_id).
-- The table holds one recorded purchase per customer, so no query can count a
-- purchase twice, and purchases also equals customers.
-- purchase_value is the total of this snapshot. It is not company revenue.
-- See docs/methodology.md for the reasoning and interpretation.

-- name: q01_purchase_value_by_gender
SELECT
    gender,
    COUNT(customer_id) AS purchases,
    SUM(purchase_amount) AS purchase_value,
    ROUND(AVG(purchase_amount), 2) AS average_purchase,
    ROUND(100 * SUM(purchase_amount) / SUM(SUM(purchase_amount)) OVER (), 1)
        AS value_share_pct
FROM customer
GROUP BY gender
ORDER BY purchase_value DESC;

-- name: q02_discounted_customers_at_or_above_average
SELECT
    customer_id,
    item_purchased,
    purchase_amount
FROM customer
WHERE discount_applied = 'Yes'
  AND purchase_amount >= (SELECT AVG(purchase_amount) FROM customer)
ORDER BY purchase_amount DESC, customer_id;

-- name: q03_top_rated_products
SELECT
    item_purchased,
    COUNT(customer_id) AS purchases,
    ROUND(AVG(review_rating), 3) AS average_rating,
    ROUND(AVG(review_rating) FILTER (WHERE NOT is_rating_imputed), 3)
        AS average_observed_rating
FROM customer
GROUP BY item_purchased
ORDER BY AVG(review_rating) DESC, item_purchased
LIMIT 5;

-- name: q04_express_versus_standard_shipping
SELECT
    shipping_type,
    COUNT(customer_id) AS purchases,
    ROUND(AVG(purchase_amount), 2) AS average_purchase,
    ROUND(STDDEV_SAMP(purchase_amount), 2) AS standard_deviation
FROM customer
WHERE shipping_type IN ('Express', 'Standard')
GROUP BY shipping_type
ORDER BY average_purchase DESC;

-- name: q05_subscription_summary
SELECT
    subscription_status,
    COUNT(customer_id) AS customers,
    ROUND(AVG(purchase_amount), 2) AS average_purchase,
    SUM(purchase_amount) AS purchase_value
FROM customer
GROUP BY subscription_status
ORDER BY purchase_value DESC;

-- name: q06_products_with_highest_discount_rate
SELECT
    item_purchased,
    COUNT(customer_id) AS purchases,
    COUNT(customer_id) FILTER (WHERE discount_applied = 'Yes') AS discounted_purchases,
    ROUND(
        100.0 * COUNT(customer_id) FILTER (WHERE discount_applied = 'Yes')
        / COUNT(customer_id), 2
    ) AS discounted_pct
FROM customer
GROUP BY item_purchased
ORDER BY discounted_pct DESC, item_purchased
LIMIT 5;

-- name: q07_customer_segments
-- No ELSE: an invalid count would stay unclassified instead of becoming Loyal.
WITH segments (sort_order, segment) AS (
    VALUES (1, 'First-Time'), (2, 'New'), (3, 'Returning'), (4, 'Loyal')
),
classified AS (
    SELECT
        customer_id,
        purchase_amount,
        CASE
            WHEN previous_purchases = 0 THEN 'First-Time'
            WHEN previous_purchases = 1 THEN 'New'
            WHEN previous_purchases BETWEEN 2 AND 10 THEN 'Returning'
            WHEN previous_purchases > 10 THEN 'Loyal'
        END AS segment
    FROM customer
)
SELECT
    s.segment,
    COUNT(c.customer_id) AS customers,
    ROUND(100.0 * COUNT(c.customer_id) / SUM(COUNT(c.customer_id)) OVER (), 1)
        AS customer_share_pct,
    COALESCE(SUM(c.purchase_amount), 0) AS purchase_value,
    ROUND(AVG(c.purchase_amount), 2) AS average_purchase
FROM segments AS s
LEFT JOIN classified AS c ON c.segment = s.segment
GROUP BY s.sort_order, s.segment
ORDER BY s.sort_order;

-- name: q08_top_three_products_per_category
WITH product_counts AS (
    SELECT category, item_purchased, COUNT(customer_id) AS purchases
    FROM customer
    GROUP BY category, item_purchased
),
ranked AS (
    SELECT
        category,
        item_purchased,
        purchases,
        ROW_NUMBER() OVER (
            PARTITION BY category ORDER BY purchases DESC, item_purchased
        ) AS position,
        RANK() OVER (PARTITION BY category ORDER BY purchases DESC) AS rank_with_ties
    FROM product_counts
)
SELECT category, position, item_purchased, purchases, rank_with_ties
FROM ranked
WHERE position <= 3
ORDER BY category, position;

-- name: q09_repeat_buyers_by_subscription
SELECT
    subscription_status,
    COUNT(customer_id) AS customers,
    COUNT(customer_id) FILTER (WHERE previous_purchases > 5) AS repeat_buyers,
    ROUND(
        100.0 * COUNT(customer_id) FILTER (WHERE previous_purchases > 5)
        / COUNT(customer_id), 1
    ) AS repeat_buyer_pct
FROM customer
GROUP BY subscription_status
ORDER BY repeat_buyers DESC;

-- name: q10_purchase_value_by_age_group
SELECT
    age_group,
    MIN(age) AS youngest,
    MAX(age) AS oldest,
    COUNT(customer_id) AS purchases,
    SUM(purchase_amount) AS purchase_value,
    ROUND(AVG(purchase_amount), 2) AS average_purchase
FROM customer
GROUP BY age_group
ORDER BY youngest;

-- Supporting analysis

-- name: s01_subscription_comparison_among_discounted_men
SELECT
    subscription_status,
    COUNT(customer_id) AS customers,
    ROUND(AVG(purchase_amount), 2) AS average_purchase,
    ROUND(STDDEV_SAMP(purchase_amount), 2) AS standard_deviation
FROM customer
WHERE gender = 'Male'
  AND discount_applied = 'Yes'
GROUP BY subscription_status
ORDER BY subscription_status;

-- name: s02_purchase_value_by_category
WITH category_totals AS (
    SELECT
        category,
        COUNT(DISTINCT item_purchased) AS products,
        COUNT(customer_id) AS purchases,
        SUM(purchase_amount) AS purchase_value,
        AVG(purchase_amount) AS average_purchase
    FROM customer
    GROUP BY category
)
SELECT
    category,
    products,
    purchases,
    ROUND(1.0 * purchases / products, 1) AS purchases_per_product,
    purchase_value,
    ROUND(average_purchase, 2) AS average_purchase,
    ROUND(100 * purchase_value / SUM(purchase_value) OVER (), 1) AS value_share_pct,
    ROUND(100 * SUM(purchase_value) OVER (ORDER BY purchase_value DESC, category)
        / SUM(purchase_value) OVER (), 1) AS cumulative_share_pct
FROM category_totals
ORDER BY purchase_value DESC, category;

-- name: s03_purchase_frequency
-- The interval represents the label; it is not a measured gap between orders.
SELECT
    purchase_frequency_days AS typical_interval_days,
    STRING_AGG(DISTINCT frequency_of_purchases, ', ' ORDER BY frequency_of_purchases)
        AS labels,
    COUNT(customer_id) AS customers,
    ROUND(AVG(purchase_amount), 2) AS average_purchase
FROM customer
GROUP BY purchase_frequency_days
ORDER BY purchase_frequency_days;

-- name: s04_headline_totals
SELECT
    COUNT(customer_id) AS purchases,
    SUM(purchase_amount) AS purchase_value,
    ROUND(AVG(purchase_amount), 2) AS average_purchase,
    ROUND(AVG(review_rating), 2) AS average_rating,
    ROUND(100 * AVG((discount_applied = 'Yes')::int), 1) AS discounted_pct,
    ROUND(100 * AVG((subscription_status = 'Yes')::int), 1) AS subscriber_pct
FROM customer;

-- name: s05_discount_comparison_among_men
SELECT
    discount_applied,
    COUNT(customer_id) AS purchases,
    SUM(purchase_amount) AS purchase_value,
    ROUND(AVG(purchase_amount), 2) AS average_purchase,
    ROUND(100 * SUM(purchase_amount) / (SELECT SUM(purchase_amount) FROM customer), 1)
        AS share_of_total_value_pct
FROM customer
WHERE gender = 'Male'
GROUP BY discount_applied
ORDER BY discount_applied;
