import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
from contextlib import asynccontextmanager
from loguru import logger

from app.config import settings
from app.db.database import init_db
from app.feishu.webhook import router as feishu_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.add(
        sys.stderr,
        level=settings.app.log_level.upper(),
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    )
    logger.info("TeamBrain starting...")
    await init_db()
    logger.info("Database initialized")
    yield
    logger.info("TeamBrain shutting down")


app = FastAPI(title="TeamBrain", version="1.0.0", lifespan=lifespan)
app.include_router(feishu_router, prefix="/feishu")


@app.get("/")
async def root():
    return {"status": "ok", "service": "TeamBrain"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=True,
    )
