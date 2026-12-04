"""User management API routes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.schemas import (
    UserResponse,
    UpdateProfileRequest,
    ChangePasswordRequest,
)
from app.db.session import get_db
from app.db.models import User
from app.services.auth_service import AuthService
from app.api.deps import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/user", tags=["user"])


@router.get("/profile", response_model=UserResponse)
async def get_profile(user: User = Depends(get_current_user)):
    """Get user profile."""
    return user


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    request: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Update user profile."""
    updated_user = await AuthService.update_profile(
        session=session,
        user=user,
        full_name=request.full_name,
        username=request.username,
    )
    return updated_user


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    request: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Change user password."""
    await AuthService.change_password(
        session=session,
        user=user,
        current_password=request.current_password,
        new_password=request.new_password,
    )
    return None


@router.delete("/account", status_code=status.HTTP_204_NO_CONTENT)
async def delete_account(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    """Delete user account."""
    await AuthService.delete_account(session=session, user=user)
    return None
