from fastapi import APIRouter
from app.config import settings
from app.services.store import get_store

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    return dict(status="ok", gemini=bool(settings.gemini_api_key), storage=get_store().kind)
