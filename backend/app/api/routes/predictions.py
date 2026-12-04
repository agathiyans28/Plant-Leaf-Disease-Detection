"""Predictions API routes."""

from fastapi import APIRouter, Depends, UploadFile, File, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
import logging
from uuid import UUID
from datetime import datetime

from config import get_settings
from app.schemas import (
    PredictionResponse,
    PredictionHistoryResponse,
    StatisticsResponse,
    HealthResponse,
)
from app.db.session import get_db, health_check as db_health
from app.db.models import User
from app.services.prediction_service import PredictionService
from app.services.cache_service import CacheService
from app.ml.inference import is_model_loaded
from app.ml.preprocessing import ImageValidator
from app.api.deps import get_current_user
from app.exceptions.http_exceptions import BadRequestException, NotFoundException

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter(prefix="/api/v1/predictions", tags=["predictions"])


def _parse_prediction_id(prediction_id: str) -> UUID:
    try:
        return UUID(prediction_id)
    except ValueError:
        raise BadRequestException("Invalid prediction ID")


@router.post("/upload", response_model=dict)
async def upload_and_predict(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Upload image and get disease prediction."""
    content = await file.read()

    valid, message = ImageValidator.validate_file(
        content, file.filename or "image", max_size=settings.MAX_UPLOAD_SIZE
    )
    if not valid:
        raise BadRequestException(message)

    try:
        result = await PredictionService.create_prediction(
            session=session,
            user_id=user.id,
            image_bytes=content,
            image_filename=file.filename,
        )
    except Exception as e:
        logger.error(f"Prediction failed: {e}", exc_info=e)
        raise BadRequestException("Prediction failed. Please try a different image.")

    return {"success": True, **result}


@router.get("/history")
async def get_prediction_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Get user prediction history."""
    predictions, total = await PredictionService.get_user_prediction_history(
        session=session,
        user_id=user.id,
        skip=skip,
        limit=limit,
    )

    return {
        "items": [PredictionHistoryResponse.model_validate(p) for p in predictions],
        "total": total,
        "skip": skip,
        "limit": limit,
    }


# Fixed paths must be declared before "/{prediction_id}", otherwise that
# route captures them (e.g. "health" would be parsed as a prediction id).
@router.get("/stats/overview", response_model=StatisticsResponse)
async def get_statistics(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Get user statistics."""
    return await PredictionService.get_user_statistics(session=session, user_id=user.id)


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Prediction subsystem health: database, Redis and model."""
    db_ok = await db_health()
    redis_ok = await CacheService.health_check()
    model_ok = is_model_loaded()

    return {
        "status": "healthy" if db_ok and redis_ok and model_ok else "degraded",
        "database": db_ok,
        "redis": redis_ok,
        "model": model_ok,
        "timestamp": datetime.utcnow(),
    }


@router.get("/{prediction_id}", response_model=PredictionResponse)
async def get_prediction(
    prediction_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Get specific prediction."""
    prediction = await PredictionService.get_prediction(
        session=session,
        prediction_id=_parse_prediction_id(prediction_id),
        user_id=user.id,
    )
    if not prediction:
        raise NotFoundException("Prediction not found")

    return prediction


@router.delete("/{prediction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_prediction(
    prediction_id: str,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Delete prediction."""
    await PredictionService.delete_prediction(
        session=session,
        prediction_id=_parse_prediction_id(prediction_id),
        user_id=user.id,
    )
    return None
