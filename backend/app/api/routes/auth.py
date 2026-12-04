"""Authentication API routes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.schemas import (
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    UserResponse,
)
from app.db.session import get_db
from app.db.models import User
from app.services.auth_service import AuthService
from app.core.security import TokenManager
from app.api.deps import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
async def register(
    request: RegisterRequest,
    session: AsyncSession = Depends(get_db),
):
    """Register new user."""
    user = await AuthService.register(
        session=session,
        username=request.username,
        email=request.email,
        password=request.password,
        full_name=request.full_name,
    )
    return user


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    session: AsyncSession = Depends(get_db),
):
    """Login user and return tokens."""
    user = await AuthService.authenticate(
        session=session,
        email=request.email,
        password=request.password,
    )
    tokens = AuthService.create_tokens(user.id)
    return {
        **tokens,
        "user": user,
    }


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    session: AsyncSession = Depends(get_db),
):
    """Refresh access token using refresh token."""
    user_id = TokenManager.verify_refresh_token(request.refresh_token)
    if not user_id:
        from app.exceptions.http_exceptions import UnauthorizedException
        raise UnauthorizedException("Invalid refresh token")

    user = await AuthService.get_user_by_id(session, user_id)
    if not user:
        from app.exceptions.http_exceptions import UnauthorizedException
        raise UnauthorizedException("User not found")

    tokens = AuthService.create_tokens(user.id)
    return {
        **tokens,
        "user": user,
    }


@router.get("/me", response_model=UserResponse)
async def get_profile(user: User = Depends(get_current_user)):
    """Get current user profile."""
    return user


@router.post("/logout")
async def logout():
    """Logout user (client-side token deletion)."""
    return {"detail": "Logged out successfully"}
