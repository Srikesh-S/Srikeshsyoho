"""place_order(): all-or-nothing, tested against the real PostgreSQL test database."""
from decimal import Decimal

import pytest

from app.models import Customer, Order, Product
from app.services import InsufficientStock, place_order


@pytest.fixture
def seeded(session_factory):
    with session_factory.begin() as s:
        customer = Customer(name="Arun", city="Chennai", email="arun@example.com")
        product = Product(name="Laptop A", attrs={"brand": "Dell"}, price=Decimal("500.00"), stock=10)
        s.add_all([customer, product])
        s.flush()
        return customer.id, product.id


def stock_and_orders(session_factory, product_id):
    with session_factory() as s:
        return s.get(Product, product_id).stock, s.query(Order).count()


def test_place_order_reduces_stock_and_creates_order(session_factory, seeded):
    customer_id, product_id = seeded
    result = place_order(customer_id, product_id, 2, session_factory=session_factory)
    assert result["stock_left"] == 8 and result["amount"] == Decimal("1000.00")
    assert stock_and_orders(session_factory, product_id) == (8, 1)


def test_insufficient_stock_changes_nothing(session_factory, seeded):
    customer_id, product_id = seeded
    with pytest.raises(InsufficientStock):
        place_order(customer_id, product_id, 50, session_factory=session_factory)
    assert stock_and_orders(session_factory, product_id) == (10, 0)


def test_forced_error_after_stock_update_rolls_back(session_factory, seeded):
    customer_id, product_id = seeded
    with pytest.raises(RuntimeError):
        place_order(customer_id, product_id, 2, session_factory=session_factory,
                    fail_after_stock_update=True)
    assert stock_and_orders(session_factory, product_id) == (10, 0)   # stock unchanged, no order
