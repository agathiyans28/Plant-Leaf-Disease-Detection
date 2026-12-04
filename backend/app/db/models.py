"""SQLAlchemy ORM models for database tables."""

from sqlalchemy import Column, String, Text, Float, Integer, DateTime, ForeignKey, Index, Boolean
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from datetime import datetime

Base = declarative_base()


class User(Base):
    """User account model."""

    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255))
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    predictions = relationship("Prediction", back_populates="user", cascade="all, delete-orphan")
    upload_history = relationship("UploadHistory", back_populates="user", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_user_email_active", "email", "is_active"),
    )


class DiseaseMetadata(Base):
    """Disease information and prevention methods."""

    __tablename__ = "disease_metadata"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    disease_name = Column(String(255), unique=True, nullable=False, index=True)
    plant_type = Column(String(100), nullable=False, index=True)
    description = Column(Text)
    symptoms = Column(Text)
    prevention = Column(Text)
    treatment = Column(Text)
    severity = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    predictions = relationship("Prediction", back_populates="disease")


class Prediction(Base):
    """Model prediction result."""

    __tablename__ = "predictions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    disease_id = Column(UUID(as_uuid=True), ForeignKey("disease_metadata.id"), nullable=True)
    predicted_disease = Column(String(255), nullable=False, index=True)
    confidence_score = Column(Float, nullable=False)
    top_5_predictions = Column(Text)
    image_hash = Column(String(64), nullable=False, index=True)
    image_filename = Column(String(255))
    image_url = Column(String(255))
    inference_time_ms = Column(Float)
    cached = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user = relationship("User", back_populates="predictions")
    disease = relationship("DiseaseMetadata", back_populates="predictions")

    __table_args__ = (
        Index("ix_prediction_user_created", "user_id", "created_at"),
        Index("ix_prediction_disease_created", "predicted_disease", "created_at"),
    )


class UploadHistory(Base):
    """File upload history tracking."""

    __tablename__ = "upload_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_size = Column(Integer)
    file_type = Column(String(50))
    upload_status = Column(String(50))
    prediction_id = Column(UUID(as_uuid=True), ForeignKey("predictions.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="upload_history")

    __table_args__ = (
        Index("ix_upload_user_created", "user_id", "created_at"),
    )


class APILog(Base):
    """API request/response logging."""

    __tablename__ = "api_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    method = Column(String(10), nullable=False)
    endpoint = Column(String(255), nullable=False)
    status_code = Column(Integer)
    response_time_ms = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    __table_args__ = (
        Index("ix_log_user_created", "user_id", "created_at"),
        Index("ix_log_endpoint_created", "endpoint", "created_at"),
    )
