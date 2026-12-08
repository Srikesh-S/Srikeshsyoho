"""Task 2b - parameterised query vs SQL injection.
Run (after sql/task2_performance.sql):  python -m scripts.task2_injection
"""
import psycopg2

from app.config import get_settings

# psycopg2 wants a plain postgresql:// URL (no "+psycopg2" driver suffix)
DSN = get_settings().database_url.replace("postgresql+psycopg2://", "postgresql://")


def get_orders(customer_id):
    """SAFE: the value travels separately from the SQL text (%s placeholder)."""
    sql = "SELECT id, customer_id, amount FROM perf.orders_big WHERE customer_id = %s ORDER BY id"
    conn = psycopg2.connect(DSN)
    try:
        with conn, conn.cursor() as cur:
            try:
                cur.execute(sql, (customer_id,))
                return cur.fetchall()
            except psycopg2.DataError:
                # "1 OR 1=1" is treated as ONE text value, not as SQL; it is not a valid
                # integer, so Postgres rejects it and we return no rows.
                return []
    finally:
        conn.close()


def get_orders_UNSAFE(customer_id):
    """DANGEROUS (demo only): builds SQL by string formatting -> injectable."""
    sql = f"SELECT id, customer_id, amount FROM perf.orders_big WHERE customer_id = {customer_id}"
    conn = psycopg2.connect(DSN)
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()
    finally:
        conn.close()


if __name__ == "__main__":
    print("Normal input     : get_orders(42)           ->", len(get_orders(42)), "rows")
    print("Injection input  : get_orders('1 OR 1=1')   ->", len(get_orders("1 OR 1=1")), "rows   (SAFE)")
    print("Same input, f-string version (what NOT to do) ->",
          len(get_orders_UNSAFE("1 OR 1=1")), "rows leaked!")
