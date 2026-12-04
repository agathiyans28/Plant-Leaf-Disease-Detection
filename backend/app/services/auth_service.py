"""Authentication service business logic."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import logging

from app.db.models import User
from app.core.security import hash_password, verify_password, TokenManager
from app.exceptions.http_exceptions import ConflictException, UnauthorizedException

logger = logging.getLogger(__name__)


class AuthService:
    """Handle authentication operations."""

    @staticmethod
    async def register(
        session: AsyncSession,
        username: str,
        email: str,
        password: str,
        full_name: Optional[str] = None,
    ) -> User:
        """Register new user."""
        stmt = select(User).where((User.email == email) | (User.username == username))
        result = await session.execute(stmt)
        existing = result.scalars().first()
        if existing:
            raise ConflictException("Email or username already registered")

        hashed_pwd = hash_password(password)
        user = User(
            username=username,
            email=email,
            hashed_password=hashed_pwd,
            full_name=full_name,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        logger.info(f"User registered: {email}")
        return user

    @staticmethod
    async def authenticate(session: AsyncSession, email: str, password: str) -> Optional[User]:
        """Authenticate user and return if valid."""
        stmt = select(User).where(User.email == email)
        result = await session.execute(stmt)
        user = result.scalars().first()
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedException("User account is inactive")
        logger.info(f"User authenticated: {email}")
        return user

    @staticmethod
    async def get_user_by_id(session: AsyncSession, user_id: str) -> Optional[User]:
        """Get user by ID."""
        stmt = select(User).where(User.id == user_id)
        result = await session.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def get_user_by_email(session: AsyncSession, email: str) -> Optional[User]:
        """Get user by email."""
        stmt = select(User).where(User.email == email)
        result = await session.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def change_password(
        session: AsyncSession,
        user: User,
        current_password: str,
        new_password: str,
    ) -> User:
        """Change user password."""
        if not verify_password(current_password, user.hashed_password):
            raise UnauthorizedException("Current password is incorrect")
        user.hashed_password = hash_password(new_password)
        await session.commit()
        await session.refresh(user)
        logger.info(f"Password changed: {user.email}")
        return user

    @staticmethod
    async def update_profile(
        session: AsyncSession,
        user: User,
        full_name: Optional[str] = None,
        username: Optional[str] = None,
    ) -> User:
        """Update user profile."""
        if username and username != user.username:
            stmt = select(User).where(User.username == username)
            result = await session.execute(stmt)
            if result.scalars().first():
                raise ConflictException("Username already taken")
            user.username = username

        if full_name is not None:
            user.full_name = full_name

        await session.commit()
        await session.refresh(user)
        logger.info(f"Profile updated: {user.email}")
        return user

    @staticmethod
    async def delete_account(session: AsyncSession, user: User) -> None:
        """Delete user account."""
        await session.delete(user)
        await session.commit()
        logger.info(f"Account deleted: {user.email}")

    @staticmethod
    def create_tokens(user_id: str) -> dict:
        """Create access and refresh tokens."""
        access_token = TokenManager.create_access_token(str(user_id))
        refresh_token = TokenManager.create_refresh_token(str(user_id))
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }
