-- =====================================================================
-- Task 2a - 200,000 rows + EXPLAIN ANALYZE before / after an index
-- Run:  docker compose exec db psql -U retail -d retail -f /sql/task2_performance.sql
-- =====================================================================
CREATE SCHEMA IF NOT EXISTS perf;
DROP TABLE IF EXISTS perf.orders_big;

CREATE TABLE perf.orders_big (
    id          SERIAL PRIMARY KEY,
    customer_id INT           NOT NULL,
    amount      NUMERIC(10,2) NOT NULL,
    status      TEXT          NOT NULL,
    created_at  TIMESTAMP     NOT NULL
);

INSERT INTO perf.orders_big (customer_id, amount, status, created_at)
SELECT (i % 20000) + 1,                                            -- 20,000 customers, 10 orders each
       round((random() * 1000)::numeric, 2),
       (ARRAY['new','paid','shipped','cancelled'])[1 + (i % 4)],
       TIMESTAMP '2025-01-01' + (i % 365) * INTERVAL '1 day'
FROM generate_series(1, 200000) AS s(i);

ANALYZE perf.orders_big;
SELECT count(*) AS rows_loaded FROM perf.orders_big;

EXPLAIN ANALYZE SELECT * FROM perf.orders_big WHERE customer_id = 12345;

CREATE INDEX idx_orders_big_customer_id ON perf.orders_big (customer_id);
ANALYZE perf.orders_big;


EXPLAIN ANALYZE SELECT * FROM perf.orders_big WHERE customer_id = 12345;
