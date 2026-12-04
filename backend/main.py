"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from contextlib import asynccontextmanager
import logging
from datetime import datetime
import asyncio

from config import get_settings
from app.utils.logger import setup_logging
from app.db.session import engine
from app.db.models import Base
from app.services.cache_service import init_redis, close_redis
from app.api.routes import auth, predictions, user
from app.ml.inference import load_engine

logger = logging.getLogger(__name__)
settings = get_settings()

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    logger.info("Application startup")

    # Load the model once; fails startup if the model file is missing.
    load_engine()

    max_retries = 30
    retry_count = 0
    while retry_count < max_retries:
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables created")
            break
        except Exception as e:
            retry_count += 1
            if retry_count < max_retries:
                logger.warning(f"Database connection failed, retrying ({retry_count}/{max_retries}): {e}")
                await asyncio.sleep(1)
            else:
                logger.error("Failed to connect to database after maximum retries")
                raise

    await init_redis()
    logger.info("Redis initialized")

    yield

    await close_redis()
    logger.info("Redis closed")

    await engine.dispose()
    logger.info("Database connection closed")

    logger.info("Application shutdown")


app = FastAPI(
    title="Plant Leaf Disease Detection API",
    description="AI-powered crop disease detection using MobileNet transfer learning",
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=settings.ALLOWED_METHODS.split(","),
    allow_headers=settings.ALLOWED_HEADERS.split(","),
)


@app.get("/health")
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/api/v1/health")
async def api_health_check():
    """Detailed health check endpoint."""
    from app.services.cache_service import CacheService
    from app.db.session import health_check as db_health
    from app.ml.inference import is_model_loaded

    db_ok = await db_health()
    redis_ok = await CacheService.health_check()
    model_ok = is_model_loaded()

    return {
        "status": "healthy" if db_ok and redis_ok and model_ok else "degraded",
        "database": db_ok,
        "redis": redis_ok,
        "model": model_ok,
        "timestamp": datetime.utcnow().isoformat(),
    }


app.include_router(auth.router)
app.include_router(predictions.router)
app.include_router(user.router)


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle uncaught exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=exc)
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
