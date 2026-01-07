from typing import Protocol, Optional
from src.db.models import RefreshToken


class IRefreshTokenRepository(Protocol):
    """
    Refresh token repository interface.

    This interface defines operations for managing refresh tokens.
    It follows the Repository pattern to abstract data access.
    """

    def create(self, user_id: int, days: int = 14) -> str:
        """
        Create a new refresh token for user.

        Args:
            user_id: User ID
            days: Token validity period in days (default: 14)

        Returns:
            Raw token string (not hashed)

        Note:
            The token is hashed before storing in database.
            This operation commits the transaction.
        """
        ...

    def find_by_token(self, token: str) -> Optional[RefreshToken]:
        """
        Find refresh token by raw token string.

        Args:
            token: Raw token string (will be hashed for lookup)

        Returns:
            RefreshToken object if found and not revoked, None otherwise
        """
        ...

    def revoke(self, token: str) -> None:
        """
        Revoke a refresh token.

        Marks the token as revoked in the database.
        This operation commits the transaction.

        Args:
            token: Raw token string to revoke
        """
        ...

    def rotate(self, old_token: str) -> tuple[str, int]:
        """
        Rotate refresh token (revoke old, create new).

        This is an atomic operation that:
        1. Validates and revokes the old token
        2. Creates a new token for the same user
        3. Commits the transaction

        Args:
            old_token: Current refresh token

        Returns:
            Tuple of (new_token, user_id)

        Raises:
            ValueError: If old token is invalid or already revoked
        """
        ...
