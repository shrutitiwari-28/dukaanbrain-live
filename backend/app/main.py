from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routes import dashboard, health, inventory, khata, transactions, voice

app = FastAPI(title="DukaanBrain API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["*"], allow_headers=["*"])
for r in (health, dashboard, voice, inventory, khata, transactions):
    app.include_router(r.router)

# If a built frontend exists (frontend/dist), serve it at "/" so no Node.js is needed to run the app.
_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if _dist.exists():
    app.mount("/", StaticFiles(directory=_dist, html=True), name="frontend")
