"""FastAPI application entrypoint for CodePulse."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.mongo_db import document_store
from app.db.sqlite_db import SessionLocal, init_sqlite, seed_initial_users_and_stats
from app.engine.executor import detect_toolchains
from app.routes import analytics, judge, problems
from app.seed.problems_seed import SEED_PROBLEMS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("codepulse.app")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite, connect MongoDB (or fallback), and seed DSA problems."""
    init_sqlite()
    with SessionLocal() as db:
        seed_initial_users_and_stats(db)

    await document_store.connect()
    await document_store.upsert_problems(SEED_PROBLEMS)
    logger.info(
        "CodePulse ready | doc_store=%s | problems=%d | toolchains=%s",
        document_store.mode,
        len(SEED_PROBLEMS),
        {k: v["available"] for k, v in detect_toolchains().items()},
    )
    yield
    await document_store.close()


settings = get_settings()

app = FastAPI(
    title="CodePulse API",
    description="Multi-language online coding judge and algorithmic performance tracking engine.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(problems.router)
app.include_router(judge.router)
app.include_router(analytics.router)


@app.get("/api/health", tags=["system"])
async def health_check():
    """Return backend health, active document database mode, and detected compiler toolchains."""
    return {
        "status": "ok",
        "service": "CodePulse",
        "sqlite": "connected",
        "document_store": document_store.mode,
        "toolchains": detect_toolchains(),
    }
