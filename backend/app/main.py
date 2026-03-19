from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import chat, feed, guide, risk


@asynccontextmanager
async def lifespan(app: FastAPI):
    # TODO: load ML model, init DuckDB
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
