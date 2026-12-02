from fastapi import APIRouter, HTTPException
from app.config import BUSINESS_PROFILES
from app.schemas.business import BusinessUpdate
from app.services.analytics import build_dashboard
from app.services.store import get_store

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard")
def dashboard():
    return build_dashboard(get_store())


@router.get("/business/profiles")
def profiles():
    return BUSINESS_PROFILES


@router.put("/business")
def update_business(body: BusinessUpdate):
    if body.business_type and body.business_type not in BUSINESS_PROFILES:
        raise HTTPException(400, "Unknown business type")
    return get_store().set_business(body.model_dump())
