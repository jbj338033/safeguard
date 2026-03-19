import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import chat, feed, guide, risk

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # DuckDB 초기화
    from app.data.duckdb_loader import get_connection

    get_connection()
    logger.info("DuckDB initialized")

    # ML 모델 사전 로딩
    if Path(settings.model_path).exists():
        from app.ml.predict import _load_model

        _load_model()
        logger.info("ML model loaded")
    else:
        logger.warning("ML model not found at %s, /api/risk/analyze will fail", settings.model_path)

    yield


app = FastAPI(title="SafeGuard API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(risk.router, prefix="/api/risk", tags=["risk"])
app.include_router(feed.router, prefix="/api/feed", tags=["feed"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(guide.router, prefix="/api/guide", tags=["guide"])


@app.get("/api/health")
async def health():
    return {"status": "ok"}
