import json
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.config import settings
from backend.app.database import Base, SessionLocal, engine
from backend.app.models import Scheme
from backend.app.routers import assistant, checklist, documents, eligibility, schemes


def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)
    dataset = Path(__file__).resolve().parents[2] / "datasets" / "schemes.json"
    if not dataset.exists():
        return
    records = json.loads(dataset.read_text(encoding="utf-8"))
    with SessionLocal() as db:
        for record in records:
            if db.get(Scheme, record["id"]) is None:
                db.add(Scheme(**record))
        db.commit()


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="PaperTrail AI API",
    description="Local-first guidance for public services and application preparation.",
    version="0.1.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type"],
)
app.include_router(schemes.router)
app.include_router(documents.router)
app.include_router(eligibility.router)
app.include_router(checklist.router)
app.include_router(assistant.router)


@app.get("/api/v1/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "papertrail-ai-api"}
