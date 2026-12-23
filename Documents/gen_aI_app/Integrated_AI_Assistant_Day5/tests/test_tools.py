from types import SimpleNamespace
from unittest.mock import Mock
from app.tools import get_customer_by_email, get_order_by_email

def test_crm_tool_returns_customer_from_mocked_db():
    db = Mock()
    customer = SimpleNamespace(name="Rahul", email="rahul@example.com", city="Chennai")
    db.query.return_value.filter.return_value.first.return_value = customer
    result = get_customer_by_email(db, "RAHUL@example.com")
    assert result == {"name": "Rahul", "email": "rahul@example.com", "city": "Chennai"}

def test_order_tool_returns_orders_from_mocked_db():
    db = Mock()
    order = SimpleNamespace(item="Headphones", status="Shipped", amount=2500)
    db.query.return_value.filter.return_value.all.return_value = [order]
    result = get_order_by_email(db, "rahul@example.com")
    assert result == [{"item": "Headphones", "status": "Shipped", "amount": 2500}]
