import uuid
from fastapi import APIRouter
from app.schemas.inventory import ItemUpsert
from app.services.store import get_store

router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("")
def list_items():
    items = get_store().list_items()
    for i in items:
        i["low"] = i["stock"] <= i["reorder_level"]
    return sorted(items, key=lambda i: (not i["low"], i["name"]))


@router.post("")
def save_item(body: ItemUpsert):
    item = body.model_dump()
    item["id"] = item["id"] or "i_" + uuid.uuid4().hex[:8]
    return get_store().upsert_item(item)
