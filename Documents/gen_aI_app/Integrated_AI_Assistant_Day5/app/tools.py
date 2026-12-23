from sqlalchemy.orm import Session
from app.database import Customer, Order

def get_customer_by_email(db: Session, email: str) -> dict | None:
    customer = db.query(Customer).filter(Customer.email == email.lower()).first()
    if not customer:
        return None
    return {"name": customer.name, "email": customer.email, "city": customer.city}

def get_order_by_email(db: Session, email: str) -> list[dict]:
    orders = db.query(Order).filter(Order.customer_email == email.lower()).all()
    return [
        {"item": order.item, "status": order.status, "amount": order.amount}
        for order in orders
    ]
