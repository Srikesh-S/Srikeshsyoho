-- =====================================================================
-- Task 1 - SQL Analysis        (PostgreSQL)
-- Run:  docker compose exec db psql -U retail -d retail -f /sql/analysis.sql
-- Everything lives in its own schema "analysis" so it never clashes with
-- the ORM tables (public.customers / orders / products) used in Tasks 3-4.
-- The script can be re-run safely.
-- =====================================================================
DROP SCHEMA IF EXISTS analysis CASCADE;
CREATE SCHEMA analysis;
SET search_path TO analysis;

CREATE TABLE customers (
    id    INT PRIMARY KEY,
    name  TEXT NOT NULL,
    city  TEXT NOT NULL
);

CREATE TABLE orders (
    id          INT PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id),
    amount      NUMERIC(10,2) NOT NULL,
    ordered_at  DATE NOT NULL
);

CREATE TABLE products (
    id    INT PRIMARY KEY,
    name  TEXT NOT NULL,
    attrs JSONB NOT NULL
);

INSERT INTO customers (id, name, city) VALUES
    (1, 'Arun',  'Chennai'),
    (2, 'Priya', 'Mumbai'),
    (3, 'Rahul', 'Chennai'),
    (4, 'Divya', 'Bangalore');

-- 101-103 are given in the brief; 104-109 are my own 6 extra orders
INSERT INTO orders (id, customer_id, amount, ordered_at) VALUES
    (101, 1,  700, '2026-01-05'),
    (102, 1,  600, '2026-02-10'),
    (103, 2,  300, '2026-01-20'),
    (104, 1,  200, '2026-03-01'),
    (105, 2,  900, '2026-02-15'),
    (106, 2,  450, '2026-03-10'),
    (107, 3,  150, '2026-01-25'),
    (108, 3,  400, '2026-02-28'),
    (109, 1,  350, '2026-03-20');

INSERT INTO products (id, name, attrs) VALUES
    (1, 'Laptop A', '{"brand":"Dell","ram":16}'),
    (2, 'Laptop B', '{"brand":"HP","ram":8}');

SELECT 'customers' AS tbl, count(*) FROM customers
UNION ALL SELECT 'orders',   count(*) FROM orders
UNION ALL SELECT 'products', count(*) FROM products;

SELECT c.id,
       c.name,
       SUM(o.amount) AS total_sales
FROM customers c
JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name
HAVING SUM(o.amount) > 1000
ORDER BY total_sales DESC;
-- Expected: Arun 1850, Priya 1650.  Rahul (550) is removed by HAVING.

SELECT c.id, c.name, c.city
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;
-- Expected: Divya.  LEFT JOIN keeps every customer; the ones with no match
-- get NULLs on the orders side, and the WHERE keeps only those.

WITH city_totals AS (
    SELECT c.city,
           c.id,
           c.name,
           COALESCE(SUM(o.amount), 0) AS total_sales
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.id     -- LEFT so customers with 0 orders still count
    GROUP BY c.city, c.id, c.name
),
ranked AS (
    SELECT city, name, total_sales,
           ROW_NUMBER() OVER (PARTITION BY city ORDER BY total_sales DESC, id) AS rn
    FROM city_totals
)
SELECT city, name AS top_customer, total_sales
FROM ranked
WHERE rn = 1
ORDER BY city;
-- Expected: Bangalore-Divya-0, Chennai-Arun-1850, Mumbai-Priya-1650

SELECT customer_id,
       id          AS order_id,
       ordered_at,
       amount,
       ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC)  AS amount_rank,
       LAG(amount)  OVER (PARTITION BY customer_id ORDER BY ordered_at)   AS previous_order_amount
FROM orders
ORDER BY customer_id, ordered_at;
-- amount_rank: 1 = biggest order of that customer.
-- previous_order_amount: amount of the customer's previous order by date (NULL for the first one).

SELECT id,
       name,
       attrs ->> 'brand'         AS brand,
       (attrs ->> 'ram')::int    AS ram_gb
FROM products
WHERE attrs @> '{"brand": "Dell"}';
-- Expected: Laptop A, Dell, 16
