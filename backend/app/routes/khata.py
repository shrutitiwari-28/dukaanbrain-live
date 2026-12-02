import uuid
from fastapi import APIRouter, HTTPException
from app.schemas.customer import CustomerUpsert
from app.services.store import get_store

router = APIRouter(prefix="/khata", tags=["khata"])


@router.get("")
def list_customers():
    return sorted(get_store().list_customers(), key=lambda c: -c["balance"])


@router.get("/{customer_id}")
def customer_detail(customer_id: str):
    store = get_store()
    cust = next((c for c in store.list_customers() if c["id"] == customer_id), None)
    if not cust:
        raise HTTPException(404, "Customer not found")
    return dict(customer=cust, transactions=[t for t in store.list_transactions() if t.get("customer_id") == customer_id])


@router.post("")
def save_customer(body: CustomerUpsert):
    cust = body.model_dump()
    cust["id"] = cust["id"] or "c_" + uuid.uuid4().hex[:8]
    return get_store().upsert_customer({**cust, "balance": 0} if not body.id else cust)
