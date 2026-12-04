"""Pydantic schemas for request/response validation."""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class RegisterRequest(BaseModel):
    """User registration request."""

    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=255)
    full_name: Optional[str] = Field(None, max_length=255)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Password must contain uppercase, lowercase, digit, and special character."""
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class LoginRequest(BaseModel):
    """User login request."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response with access and refresh tokens."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class RefreshTokenRequest(BaseModel):
    """Refresh token request."""

    refresh_token: str


class UserResponse(BaseModel):
    """User data response."""

    id: UUID
    username: str
    email: str
    full_name: Optional[str]
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UpdateProfileRequest(BaseModel):
    """Update user profile request."""

    full_name: Optional[str] = Field(None, max_length=255)
    username: Optional[str] = Field(None, min_length=3, max_length=50)


class ChangePasswordRequest(BaseModel):
    """Change password request."""

    current_password: str
    new_password: str = Field(..., min_length=8)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Password must contain uppercase, lowercase, and digit."""
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class DiseaseMetadataResponse(BaseModel):
    """Disease metadata response."""

    id: UUID
    disease_name: str
    plant_type: str
    description: Optional[str]
    symptoms: Optional[str]
    prevention: Optional[str]
    treatment: Optional[str]
    severity: Optional[str]

    class Config:
        from_attributes = True


class PredictionResponse(BaseModel):
    """Prediction result response."""

    id: UUID
    predicted_disease: str
    confidence_score: float
    top_5_predictions: Optional[str]
    image_filename: Optional[str]
    image_url: Optional[str]
    inference_time_ms: Optional[float]
    cached: bool
    created_at: datetime
    disease: Optional[DiseaseMetadataResponse]

    class Config:
        from_attributes = True


class PredictionHistoryResponse(BaseModel):
    """Prediction history item."""

    id: UUID
    predicted_disease: str
    confidence_score: float
    created_at: datetime

    class Config:
        from_attributes = True


class StatisticsResponse(BaseModel):
    """User statistics response."""

    total_predictions: int
    total_uploads: int
    unique_diseases: int
    average_confidence: float
    recent_predictions: List[PredictionHistoryResponse]


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    database: bool
    redis: bool
    model: bool
    timestamp: datetime
