import math

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer
from app.schemas import CustomerCreate, CustomerOut, CustomerPage, CustomerUpdate
from app.security import require_api_key

# dependencies=[...] protects EVERY route in this router with the API key
router = APIRouter(
    prefix="/customers", tags=["customers"], dependencies=[Depends(require_api_key)]
)


def _get_or_404(db: Session, customer_id: int) -> Customer:
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.post("", response_model=CustomerOut, status_code=201)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    customer = Customer(**payload.model_dump())
    db.add(customer)
    try:
        db.commit()
    except IntegrityError:  # UNIQUE(email) violated
        db.rollback()
        raise HTTPException(status_code=409, detail="A customer with this email already exists")
    db.refresh(customer)
    return customer


@router.get("", response_model=CustomerPage)
def list_customers(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    total = db.scalar(select(func.count()).select_from(Customer)) or 0
    items = db.scalars(
        select(Customer).order_by(Customer.id).offset((page - 1) * per_page).limit(per_page)
    ).all()
    return CustomerPage(
        items=[CustomerOut.model_validate(c) for c in items],
        page=page,
        per_page=per_page,
        total=total,
        pages=math.ceil(total / per_page) if total else 0,
    )


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, customer_id)


@router.put("/{customer_id}", response_model=CustomerOut)
def update_customer(customer_id: int, payload: CustomerUpdate, db: Session = Depends(get_db)):
    customer = _get_or_404(db, customer_id)
    for field, value in payload.model_dump().items():
        setattr(customer, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="A customer with this email already exists")
    db.refresh(customer)
    return customer


@router.delete("/{customer_id}", status_code=204, response_class=Response)
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = _get_or_404(db, customer_id)
    db.delete(customer)
    try:
        db.commit()
    except IntegrityError:  # customer still has orders -> foreign key blocks the delete
        db.rollback()
        raise HTTPException(status_code=409, detail="Customer has orders and cannot be deleted")
    return Response(status_code=204)
