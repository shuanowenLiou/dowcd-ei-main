"""
Token management service.

This service encapsulates all token-related business operations including
authentication, token refresh, and logout.
"""

from dataclasses import dataclass
from typing import Callable
from src.domain.auth.repositories.user import IUserRepository
from src.domain.auth.repositories.refresh_token import IRefreshTokenRepository
from src.domain.auth.exceptions import InvalidCredentials, InvalidRefreshToken


@dataclass
class TokenPair:
    """DTO for access and refresh tokens."""

    access_token: str
    refresh_token: str

    def to_dict(self) -> dict:
        """Convert to dictionary for API response."""
        return {
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "token_type": "bearer",
        }


class TokenService:
    """
    Token domain service.

    Handles authentication, token generation, refresh, and revocation.
    """

    def __init__(
        self,
        user_repo: IUserRepository,
        refresh_token_repo: IRefreshTokenRepository,
        verify_password_fn: Callable[[str, str], bool],
        issue_access_token_fn: Callable[[int], str],
    ):
        """
        Initialize TokenService with dependencies.

        Args:
            user_repo: User repository implementation
            refresh_token_repo: Refresh token repository implementation
            verify_password_fn: Function to verify passwords (from auth.hasher)
            issue_access_token_fn: Function to issue JWT access tokens (from auth.tokens)
        """
        self.user_repo = user_repo
        self.refresh_token_repo = refresh_token_repo
        self.verify_password = verify_password_fn
        self.issue_access_token = issue_access_token_fn

    def authenticate(self, account: str, password: str) -> TokenPair:
        """
        Authenticate user and return token pair.

        Business rules:
        1. User must exist
        2. Password must match stored hash
        3. Generate both access and refresh tokens

        Args:
            account: User account
            password: Plain text password

        Returns:
            TokenPair with access and refresh tokens

        Raises:
            InvalidCredentials: If account not found or password incorrect
        """
        # Fetch user
        user = self.user_repo.get_by_account(account)
        if not user:
            raise InvalidCredentials("Invalid account or password")

        # Verify password
        if not self.verify_password(user.password, password):
            raise InvalidCredentials("Invalid account or password")

        # Generate tokens
        access_token = self.issue_access_token(user.id)
        refresh_token = self.refresh_token_repo.create(user.id)

        return TokenPair(access_token, refresh_token)

    def refresh(self, refresh_token: str) -> TokenPair:
        """
        Refresh access token using refresh token.

        Business rules:
        1. Old refresh token is revoked (rotation)
        2. New refresh token is generated
        3. New access token is generated

        Args:
            refresh_token: Current refresh token

        Returns:
            TokenPair with new access and refresh tokens

        Raises:
            InvalidRefreshToken: If refresh token is invalid, expired, or revoked
        """
        try:
            # Rotate refresh token (revoke old, create new)
            new_refresh_token, user_id = self.refresh_token_repo.rotate(refresh_token)
        except ValueError as e:
            raise InvalidRefreshToken(str(e)) from e

        # Generate new access token
        new_access_token = self.issue_access_token(user_id)

        return TokenPair(new_access_token, new_refresh_token)

    def revoke(self, refresh_token: str) -> None:
        """
        Revoke refresh token (logout).

        Business rules:
        1. Refresh token is marked as revoked
        2. Access token remains valid until expiration (stateless JWT)

        Args:
            refresh_token: Refresh token to revoke

        Note:
            This does not invalidate the access token immediately.
            Access tokens are stateless JWTs and remain valid until expiration.
        """
        self.refresh_token_repo.revoke(refresh_token)
