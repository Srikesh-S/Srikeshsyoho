"""Business logic. place_order is ONE database transaction: all-or-nothing."""
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.database import SessionLocal
from app.models import Customer, Order, Product


class InsufficientStock(Exception):
    pass


class NotFound(Exception):
    pass


def place_order(
    customer_id: int,
    product_id: int,
    qty: int,
    *,
    session_factory: sessionmaker = SessionLocal,
    fail_after_stock_update: bool = False,   # only used to PROVE rollback in the demo / tests
) -> dict:
    """Reduce stock and insert the order in a single transaction.

    `session_factory.begin()` opens a transaction, COMMITs when the block ends normally and
    ROLLBACKs if any exception escapes - so a failure at any point undoes everything.
    """
    if qty <= 0:
        raise ValueError("qty must be a positive number")

    with session_factory.begin() as session:
        if session.get(Customer, customer_id) is None:
            raise NotFound(f"customer {customer_id} not found")

        # FOR UPDATE locks the product row until the transaction ends, so two people
        # buying the last items at the same time cannot both succeed (no overselling).
        product = session.execute(
            select(Product).where(Product.id == product_id).with_for_update()
        ).scalar_one_or_none()
        if product is None:
            raise NotFound(f"product {product_id} not found")

        if product.stock < qty:
            raise InsufficientStock(
                f"only {product.stock} in stock, {qty} requested"
            )

        product.stock -= qty
        session.flush()  # sends the UPDATE now (still uncommitted, inside the transaction)

        if fail_after_stock_update:
            raise RuntimeError("Simulated crash AFTER the stock update")

        order = Order(
            customer_id=customer_id,
            product_id=product_id,
            qty=qty,
            amount=product.price * qty,
        )
        session.add(order)
        session.flush()  # fills order.id
        return {"order_id": order.id, "amount": order.amount, "stock_left": product.stock}
