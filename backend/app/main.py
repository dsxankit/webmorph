import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.database import SessionLocal, init_db
from app.db.seed import seed_database
from app.routers import morph, operations
from app.services.intent_engine import check_llm_health
from app.routers import feedback, morph, operations

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    with SessionLocal() as db:
        seed_database(db, force_reset=False)
    yield


app = FastAPI(title=settings.app_name, version="0.4.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(operations.router)
app.include_router(morph.router)
app.include_router(feedback.router)


@app.get("/api/health")
async def health_check():
    llm_status = await check_llm_health()
    return {
        "status": "ok",
        "service": settings.app_name,
        "llm": llm_status,
    }