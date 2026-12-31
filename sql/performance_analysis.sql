-- Compare execution plans with and without an index, using psql.
-- Everything runs inside a transaction that is rolled back.
\pset pager off
\pset footer off
BEGIN;
SET LOCAL max_parallel_workers_per_gather = 0;  -- Keep the plans easy to compare.

\echo '--- 1. Aggregate over the whole table (3,900 rows), no index'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF)
SELECT category, SUM(purchase_amount) FROM customer GROUP BY category;

CREATE INDEX trial_category ON customer (category);
\echo '--- 2. Same query with an index on category'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF)
SELECT category, SUM(purchase_amount) FROM customer GROUP BY category;

\echo '--- 3. Selective filter (one state), no index'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF)
SELECT AVG(purchase_amount) FROM customer WHERE location = 'Kansas';

CREATE INDEX trial_location ON customer (location);
\echo '--- 4. Same filter with an index on location'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF)
SELECT AVG(purchase_amount) FROM customer WHERE location = 'Kansas';

-- Repeat the rows 100 times to see the effect of size. For timing only.
CREATE TEMP TABLE customer_x100 ON COMMIT DROP AS
SELECT c.* FROM customer AS c CROSS JOIN generate_series(1, 100);
ANALYZE customer_x100;
\echo '--- 5. Selective filter on 390,000 rows, no index'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF)
SELECT AVG(purchase_amount) FROM customer_x100 WHERE location = 'Kansas';

CREATE INDEX trial_x100 ON customer_x100 (location) INCLUDE (purchase_amount);
\echo '--- 6. Same filter with a covering index'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF)
SELECT AVG(purchase_amount) FROM customer_x100 WHERE location = 'Kansas';

ROLLBACK;
