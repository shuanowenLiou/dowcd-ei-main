from typing import Protocol, Optional
from src.db.models import User


class IUserRepository(Protocol):
    """
    User repository interface for dependency inversion.

    This is a Protocol (structural subtyping), so any class implementing
    these methods can be used as a user repository.
    """

    def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User ID

        Returns:
            User object if found, None otherwise
        """
        ...

    def get_by_account(self, account: str) -> Optional[User]:
        """
        Get user by account name.

        Args:
            account: User account name

        Returns:
            User object if found, None otherwise
        """
        ...

    def exists(self, user_id: int) -> bool:
        """
        Check if user exists.

        Args:
            user_id: User ID

        Returns:
            True if user exists, False otherwise
        """
        ...

    def create(self, account: str, password_hash: str, hospital_id: Optional[int] = None) -> User:
        """
        Create a new user.

        Args:
            account: User account name (must be unique)
            password_hash: Hashed password (use hash_password() before calling)
            hospital_id: Optional hospital ID

        Returns:
            Created User object with generated ID

        Note:
            This method flushes the session to get the user ID but does NOT commit.
            The caller is responsible for committing the transaction.
        """
        ...

    def get_with_roles(self, user_id: int) -> Optional[User]:
        """
        Get user with roles eagerly loaded (避免 N+1).

        This method should use eager loading (e.g., SQLAlchemy joinedload)
        to fetch the user along with all associated roles in a single query.

        Args:
            user_id: User ID

        Returns:
            User object with roles pre-loaded, None if not found
        """
        ...
