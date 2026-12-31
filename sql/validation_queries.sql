-- Data checks. Every row should show failures = 0.

-- name: data_checks
SELECT 'Row count is 3,900' AS check_name, ABS(COUNT(*) - 3900) AS failures
FROM customer
UNION ALL
SELECT 'Purchase value is 233,081', ABS(SUM(purchase_amount) - 233081) FROM customer
UNION ALL
SELECT 'Imputed ratings are 37', ABS(COUNT(*) FILTER (WHERE is_rating_imputed) - 37)
FROM customer
UNION ALL
SELECT 'Customer IDs are unique', COUNT(*) - COUNT(DISTINCT customer_id) FROM customer
UNION ALL
-- A row value IS NOT NULL only when every one of its columns is not null.
SELECT 'No row contains a null', COUNT(*) FILTER (WHERE NOT (c IS NOT NULL))
FROM customer AS c
UNION ALL
SELECT 'Segments follow the documented rule', COUNT(*)
FROM customer
WHERE customer_segment IS DISTINCT FROM CASE
    WHEN previous_purchases = 0 THEN 'First-Time'
    WHEN previous_purchases = 1 THEN 'New'
    WHEN previous_purchases BETWEEN 2 AND 10 THEN 'Returning'
    WHEN previous_purchases > 10 THEN 'Loyal'
END
UNION ALL
SELECT 'Each item has one category', COUNT(*)
FROM (
    SELECT item_purchased
    FROM customer
    GROUP BY item_purchased
    HAVING COUNT(DISTINCT category) > 1
) AS conflicting_items
UNION ALL
SELECT 'Each frequency label has one interval', COUNT(*)
FROM (
    SELECT frequency_of_purchases
    FROM customer
    GROUP BY frequency_of_purchases
    HAVING COUNT(DISTINCT purchase_frequency_days) > 1
) AS conflicting_labels;
