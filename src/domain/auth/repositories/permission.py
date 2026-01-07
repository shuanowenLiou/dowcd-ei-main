from typing import Protocol, Set
from src.db.models import Permission


class IPermissionRepository(Protocol):
    """
    Permission repository interface for dependency inversion.

    This is a Protocol (structural subtyping), so any class implementing
    these methods can be used as a permission repository.
    """

    def get_user_permissions(self, user_id: int) -> Set[str]:
        """
        Get all permissions for a user.

        Args:
            user_id: User ID

        Returns:
            Set of permission keys in format "action:resource"
            Example: {"read:user", "create:hospital", "delete:queue_count"}
        """
        ...

    def invalidate_cache(self, user_id: int) -> None:
        """
        Invalidate permission cache for a specific user.

        This should be called when user's roles or permissions change.

        Args:
            user_id: User ID
        """
        ...

    def get_or_create(self, resource: str, action: str) -> Permission:
        """
        Get permission by resource and action, or create if not exists.

        This method is idempotent - calling it multiple times with
        the same resource and action will not create duplicates.

        Args:
            resource: Resource name (e.g., 'user', 'hospital')
            action: Action name (e.g., 'read', 'create', 'delete')

        Returns:
            Permission object (existing or newly created)
        """
        ...

    def assign_to_role(self, permission_id: int, role_id: int) -> None:
        """
        Assign permission to role.

        Creates a role_permission association in the database.
        This operation is committed immediately.

        Args:
            permission_id: Permission ID
            role_id: Role ID
        """
        ...