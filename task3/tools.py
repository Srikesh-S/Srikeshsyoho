import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "orders.db"
CUSTOMERS = {
    1: {"customer_id": 1, "name": "Arun", "plan": "Basic"},
    2: {"customer_id": 2, "name": "Priya", "plan": "Premium"},
    3: {"customer_id": 3, "name": "Rahul", "plan": "Standard"},
}

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS orders (order_id INTEGER PRIMARY KEY, status TEXT NOT NULL)")
        conn.executemany("INSERT OR IGNORE INTO orders(order_id,status) VALUES (?,?)", [
            (1042, "out for delivery"), (1043, "processing"), (1044, "delivered")
        ])

def get_customer(customer_id: int):
    result = CUSTOMERS.get(int(customer_id))
    return result or {"error": f"Customer {customer_id} was not found."}

def get_order_status(order_id: int):
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("SELECT order_id,status FROM orders WHERE order_id=?", (int(order_id),)).fetchone()
    return {"order_id": row[0], "status": row[1]} if row else {"error": f"Order {order_id} was not found."}

def dispatch_tool(name, args):
    allowed = {"get_customer": get_customer, "get_order_status": get_order_status}
    function = allowed.get(name)
    if function is None:
        return {"error": f"Tool '{name}' is not allowed or does not exist."}
    try:
        return function(**args)
    except (TypeError, ValueError) as exc:
        return {"error": f"Invalid arguments for {name}: {exc}"}


