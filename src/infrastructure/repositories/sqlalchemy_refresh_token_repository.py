import os
import base64
import hashlib
from typing import Optional
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from src.db.models import RefreshToken


class SQLAlchemyRefreshTokenRepository:
    """
    Refresh token repository implementation using SQLAlchemy.

    This class implements the IRefreshTokenRepository protocol.
    It handles token hashing, validation, and database operations.
    """

    def __init__(self, db: Session):
        """
        Initialize repository with database session.

        Args:
            db: SQLAlchemy Session instance
        """
        self.db = db

    def _hash_token(self, raw_token: str) -> str:
        """
        Hash token using SHA256.

        Args:
            raw_token: Raw token string

        Returns:
            Hexadecimal hash string
        """
        return hashlib.sha256(raw_token.encode()).hexdigest()

    def _generate_raw_token(self) -> str:
        """
        Generate random token string.

        Returns:
            URL-safe base64 encoded random string (32 bytes)
        """
        return base64.urlsafe_b64encode(os.urandom(32)).decode().rstrip("=")

    def create(self, user_id: int, days: int = 14) -> str:
        """
        Create a new refresh token for user.

        Args:
            user_id: User ID
            days: Token validity period in days (default: 14)

        Returns:
            Raw token string (not hashed)
        """
        raw_token = self._generate_raw_token()
        token_hash = self._hash_token(raw_token)

        refresh_token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=days),
            revoked=False,
        )

        self.db.add(refresh_token)
        self.db.commit()

        return raw_token

    def find_by_token(self, token: str) -> Optional[RefreshToken]:
        """
        Find refresh token by raw token string.

        Args:
            token: Raw token string (will be hashed for lookup)

        Returns:
            RefreshToken object if found and not revoked, None otherwise
        """
        token_hash = self._hash_token(token)
        return (
            self.db.query(RefreshToken)
            .filter_by(token_hash=token_hash)
            .one_or_none()
        )

    def revoke(self, token: str) -> None:
        """
        Revoke a refresh token.

        Marks the token as revoked in the database.

        Args:
            token: Raw token string to revoke
        """
        refresh_token = self.find_by_token(token)
        if refresh_token:
            refresh_token.revoked = True
            self.db.add(refresh_token)
            self.db.commit()

    def rotate(self, old_token: str) -> tuple[str, int]:
        """
        Rotate refresh token (revoke old, create new).

        Args:
            old_token: Current refresh token

        Returns:
            Tuple of (new_token, user_id)

        Raises:
            ValueError: If old token is invalid or already revoked
        """
        # Find and validate old token
        old_refresh_token = self.find_by_token(old_token)

        if not old_refresh_token:
            raise ValueError("Refresh token not found")

        if old_refresh_token.revoked:
            raise ValueError("Refresh token has been revoked")

        now = datetime.now(timezone.utc)
        if old_refresh_token.expires_at < now:
            raise ValueError("Refresh token has expired")

        user_id = old_refresh_token.user_id

        # Revoke old token
        old_refresh_token.revoked = True
        self.db.add(old_refresh_token)

        # Create new token
        new_token = self.create(user_id)

        return new_token, user_id
