-- =====================================================================
-- Task 2c - NOT NULL, UNIQUE, FOREIGN KEY and CHECK: one violation each
-- Run:  docker compose exec db psql -U retail -d retail -f /sql/task2_constraints.sql
-- psql keeps going after an error, so you will see all four messages.
-- =====================================================================
CREATE SCHEMA IF NOT EXISTS perf;
DROP TABLE IF EXISTS perf.account_orders;
DROP TABLE IF EXISTS perf.accounts;

CREATE TABLE perf.accounts (
    id    SERIAL PRIMARY KEY,
    email TEXT NOT NULL,                                   -- NOT NULL
    name  TEXT NOT NULL,
    age   INT,
    CONSTRAINT uq_accounts_email UNIQUE (email),           -- UNIQUE
    CONSTRAINT ck_accounts_age_adult CHECK (age >= 18)     -- CHECK
);

CREATE TABLE perf.account_orders (
    id         SERIAL PRIMARY KEY,
    account_id INT NOT NULL,
    total      NUMERIC(10,2) NOT NULL,
    CONSTRAINT fk_account_orders_account                   -- FOREIGN KEY
        FOREIGN KEY (account_id) REFERENCES perf.accounts (id)
);

-- one valid row so the UNIQUE / FK tests have something to collide with
INSERT INTO perf.accounts (email, name, age) VALUES ('arun@example.com', 'Arun', 30);

INSERT INTO perf.accounts (email, name, age) VALUES (NULL, 'Nobody', 25);

INSERT INTO perf.accounts (email, name, age) VALUES ('arun@example.com', 'Arun Clone', 28);

INSERT INTO perf.accounts (email, name, age) VALUES ('kid@example.com', 'Kid', 15);
 ---'
INSERT INTO perf.account_orders (account_id, total) VALUES (999, 100);
