"""Task 3 - prove that place_order() is atomic.
Run (after `alembic upgrade head`):  python -m scripts.task3_demo
"""
from decimal import Decimal

from sqlalchemy import select

from app.database import SessionLocal, engine
from app.models import Customer, Product
from app.services import InsufficientStock, place_order


def seed() -> tuple[int, int]:
    """Create demo customer/product if missing and reset stock to 10. Returns their ids."""
    with SessionLocal.begin() as s:
        customer = s.scalar(select(Customer).where(Customer.email == "arun@example.com"))
        if customer is None:
            customer = Customer(name="Arun", city="Chennai", email="arun@example.com", phone="9876543210")
            s.add(customer)
        product = s.scalar(select(Product).where(Product.name == "Laptop A"))
        if product is None:
            product = Product(name="Laptop A", attrs={"brand": "Dell", "ram": 16},
                              price=Decimal("50000.00"), stock=10)
            s.add(product)
        s.flush()
        product.stock = 10
        return customer.id, product.id


def stock_of(product_id: int) -> int:
    with SessionLocal() as s:
        return s.get(Product, product_id).stock


if __name__ == "__main__":
    customer_id, product_id = seed()
    print(f"Starting stock: {stock_of(product_id)}\n")

    # 1) forced failure AFTER the stock UPDATE -> everything must roll back
    try:
        place_order(customer_id, product_id, 2, fail_after_stock_update=True)
    except RuntimeError as exc:
        print(f"Error raised: {exc}")
    print(f"Forced failure: rolled back, stock still {stock_of(product_id)}\n")

    # 2) normal order
    before = stock_of(product_id)
    result = place_order(customer_id, product_id, 2)
    print(f"Order placed: stock {before} -> {stock_of(product_id)}   (order id {result['order_id']}, amount {result['amount']})\n")

    # 3) not enough stock -> rejected, nothing changes
    try:
        place_order(customer_id, product_id, 999)
    except InsufficientStock as exc:
        print(f"Insufficient stock: {exc} -> stock still {stock_of(product_id)}\n")

    print("Connection pool:", engine.pool.status())
