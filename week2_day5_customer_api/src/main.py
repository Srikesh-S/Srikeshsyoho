import hashlib
import hmac
import logging
from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from src.auth import require_api_key
from src.config import settings
from src.database import get_db
from src.models import Customer
from src.schemas import CustomerCreate, CustomerOut, CustomerUpdate

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Customer Management API", version="1.0.0")

def record_webhook_event(payload: bytes):
    logger.info("Accepted customer webhook event: %s", payload.decode("utf-8", errors="replace"))

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/customers", response_model=CustomerOut, status_code=status.HTTP_201_CREATED,
          dependencies=[Depends(require_api_key)])
def create_customer(data: CustomerCreate, db: Session = Depends(get_db)):
    customer = Customer(**data.model_dump())
    db.add(customer)
    try:
        db.commit()
        db.refresh(customer)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")
    return customer

@app.get("/customers", response_model=list[CustomerOut], dependencies=[Depends(require_api_key)])
def list_customers(page: int = Query(1, ge=1), per_page: int = Query(10, ge=1, le=100),
                   db: Session = Depends(get_db)):
    stmt = select(Customer).order_by(Customer.id).offset((page - 1) * per_page).limit(per_page)
    return list(db.scalars(stmt).all())

@app.get("/customers/{customer_id}", response_model=CustomerOut, dependencies=[Depends(require_api_key)])
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer

@app.put("/customers/{customer_id}", response_model=CustomerOut, dependencies=[Depends(require_api_key)])
def update_customer(customer_id: int, data: CustomerUpdate, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(customer, key, value)
    try:
        db.commit()
        db.refresh(customer)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")
    return customer

@app.delete("/customers/{customer_id}", status_code=status.HTTP_204_NO_CONTENT,
            dependencies=[Depends(require_api_key)])
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    db.delete(customer)
    db.commit()
    return None

@app.post("/webhooks/customer-events")
async def customer_webhook(request: Request, background_tasks: BackgroundTasks,
                           x_signature: str | None = Header(default=None, alias="X-Signature")):
    raw_body = await request.body()
    if not x_signature:
        raise HTTPException(status_code=401, detail="Missing signature")
    expected = "sha256=" + hmac.new(
        settings.webhook_secret.encode("utf-8"), raw_body, hashlib.sha256
    ).hexdigest()
    if not hmac.compare_digest(x_signature, expected):
        raise HTTPException(status_code=401, detail="Invalid signature")
    background_tasks.add_task(record_webhook_event, raw_body)
    return {"status": "accepted"}
