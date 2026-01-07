from typing import Protocol, Optional
from src.db.models import Role


class IRoleRepository(Protocol):
    """
    Role repository interface.

    This interface defines operations for managing roles in the system.
    It follows the Repository pattern to abstract data access.
    """

    def get_by_name(self, name: str) -> Optional[Role]:
        """
        Get role by name.

        Args:
            name: Role name (e.g., 'admin', 'viewer')

        Returns:
            Role object if found, None otherwise
        """
        ...

    def get_by_id(self, role_id: int) -> Optional[Role]:
        """
        Get role by ID.

        Args:
            role_id: Role ID

        Returns:
            Role object if found, None otherwise
        """
        ...

    def assign_to_user(self, user_id: int, role_id: int) -> None:
        """
        Assign role to user.

        Creates a user_role association in the database.
        This operation is committed immediately.

        Args:
            user_id: User ID
            role_id: Role ID
        """
        ...

    def get_or_create(self, name: str) -> Role:
        """
        Get role by name, or create if not exists.

        This method is idempotent - calling it multiple times with
        the same name will not create duplicates.

        Args:
            name: Role name (e.g., 'admin', 'viewer')

        Returns:
            Role object (existing or newly created)
        """
        ...
