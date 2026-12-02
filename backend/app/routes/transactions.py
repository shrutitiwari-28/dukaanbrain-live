from fastapi import APIRouter
from app.services.store import get_store

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("")
def list_transactions(type: str | None = None, limit: int = 100):
    txns = get_store().list_transactions()
    if type:
        txns = [t for t in txns if t["type"] == type]
    return txns[:limit]
