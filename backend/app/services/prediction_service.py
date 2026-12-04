"""Prediction service for ML inference and database storage."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from sqlalchemy.orm import selectinload
import hashlib
import json
import logging
from typing import Optional, Dict
from uuid import UUID

from app.db.models import Prediction
from app.services.cache_service import CacheService
from app.ml.inference import get_engine
from app.exceptions.http_exceptions import NotFoundException

logger = logging.getLogger(__name__)


class PredictionService:
    """Handle prediction operations."""

    @staticmethod
    async def create_prediction(
        session: AsyncSession,
        user_id: UUID,
        image_bytes: bytes,
        image_filename: str,
        image_url: Optional[str] = None,
    ) -> Dict:
        """Run (or reuse a cached) prediction and save it to the user's history."""
        image_hash = hashlib.sha256(image_bytes).hexdigest()
        cache_key = f"prediction:{image_hash}"

        cached = await CacheService.get(cache_key)
        if cached:
            logger.info(f"Prediction cache hit: {image_hash}")
            prediction_data = {**cached, "cached": True}
        else:
            result = get_engine().predict_from_bytes(image_bytes)
            prediction_data = {
                "predicted_disease": result["predicted_disease"],
                "confidence_score": result["confidence_score"],
                "top_5_predictions": json.dumps(result["top_5_predictions"]),
                "inference_time_ms": result["inference_time_ms"],
                "cached": False,
            }
            await CacheService.set(cache_key, prediction_data)

        # Every upload is recorded, including cache hits.
        prediction = Prediction(
            user_id=user_id,
            predicted_disease=prediction_data["predicted_disease"],
            confidence_score=prediction_data["confidence_score"],
            top_5_predictions=prediction_data["top_5_predictions"],
            image_hash=image_hash,
            image_filename=image_filename,
            image_url=image_url,
            inference_time_ms=prediction_data["inference_time_ms"],
            cached=prediction_data["cached"],
        )
        session.add(prediction)
        await session.commit()
        await session.refresh(prediction)

        logger.info(f"Prediction saved: {prediction.id} for user {user_id} (cached={prediction.cached})")
        return {"id": str(prediction.id), **prediction_data}

    @staticmethod
    async def get_prediction(session: AsyncSession, prediction_id: UUID, user_id: UUID) -> Optional[Prediction]:
        """Get prediction by ID."""
        stmt = (
            select(Prediction)
            .options(selectinload(Prediction.disease))  # avoid async lazy-load when serializing
            .where((Prediction.id == prediction_id) & (Prediction.user_id == user_id))
        )
        result = await session.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def delete_prediction(session: AsyncSession, prediction_id: UUID, user_id: UUID) -> bool:
        """Delete prediction."""
        prediction = await PredictionService.get_prediction(session, prediction_id, user_id)
        if not prediction:
            raise NotFoundException("Prediction not found")

        await session.delete(prediction)
        await session.commit()
        logger.info(f"Prediction deleted: {prediction_id}")
        return True

    @staticmethod
    async def get_user_prediction_history(
        session: AsyncSession,
        user_id: UUID,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple:
        """Get user prediction history with pagination."""
        stmt = select(Prediction).where(Prediction.user_id == user_id).order_by(
            Prediction.created_at.desc()
        ).offset(skip).limit(limit)

        result = await session.execute(stmt)
        predictions = result.scalars().all()

        count_stmt = select(func.count(Prediction.id)).where(Prediction.user_id == user_id)
        count_result = await session.execute(count_stmt)
        total = count_result.scalar()

        return predictions, total

    @staticmethod
    async def get_user_statistics(session: AsyncSession, user_id: UUID) -> Dict:
        """Get user statistics."""
        from app.schemas import PredictionHistoryResponse

        stmt = select(func.count(Prediction.id)).where(Prediction.user_id == user_id)
        result = await session.execute(stmt)
        total_predictions = result.scalar() or 0

        stmt = select(func.count(func.distinct(Prediction.predicted_disease))).where(
            Prediction.user_id == user_id
        )
        result = await session.execute(stmt)
        unique_diseases = result.scalar() or 0

        stmt = select(func.avg(Prediction.confidence_score)).where(Prediction.user_id == user_id)
        result = await session.execute(stmt)
        avg_confidence = float(result.scalar() or 0)

        stmt = select(Prediction).where(Prediction.user_id == user_id).order_by(
            Prediction.created_at.desc()
        ).limit(5)
        result = await session.execute(stmt)
        recent = result.scalars().all()

        return {
            "total_predictions": total_predictions,
            "total_uploads": total_predictions,
            "unique_diseases": unique_diseases,
            "average_confidence": round(avg_confidence, 4),
            "recent_predictions": [PredictionHistoryResponse.model_validate(p) for p in recent],
        }
