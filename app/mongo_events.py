"""Task 3 - store 5 order events in MongoDB and total them per customer with $group.
Run:  python -m app.mongo_events
"""
from datetime import datetime, timezone

from pymongo import MongoClient

from app.config import get_settings

EVENTS = [
    {"order_id": 101, "customer_id": 1, "amount": 700, "type": "order_placed"},
    {"order_id": 102, "customer_id": 1, "amount": 600, "type": "order_placed"},
    {"order_id": 103, "customer_id": 2, "amount": 300, "type": "order_placed"},
    {"order_id": 104, "customer_id": 3, "amount": 450, "type": "order_placed"},
    {"order_id": 105, "customer_id": 2, "amount": 200, "type": "order_placed"},
]

PIPELINE = [
    {"$group": {"_id": "$customer_id", "total": {"$sum": "$amount"}, "orders": {"$sum": 1}}},
    {"$sort": {"_id": 1}},
]


def run() -> list[dict]:
    settings = get_settings()
    client = MongoClient(settings.mongo_url, serverSelectionTimeoutMS=3000)
    collection = client[settings.mongo_db]["order_events"]

    collection.delete_many({})   # makes the script safe to re-run
    now = datetime.now(timezone.utc)
    collection.insert_many([{**event, "created_at": now} for event in EVENTS])
    print(f"Stored {collection.count_documents({})} order events in MongoDB")

    totals = list(collection.aggregate(PIPELINE))
    print("Mongo totals:")
    for row in totals:
        print(f"  customer {row['_id']} -> {row['total']}   ({row['orders']} orders)")
    client.close()
    return totals


if __name__ == "__main__":
    run()
