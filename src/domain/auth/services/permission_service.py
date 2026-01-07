from src.domain.auth.repositories.permission import IPermissionRepository
from src.domain.auth.exceptions import PermissionDenied


class PermissionService:
    """
    Permission checking service containing pure business logic.

    This service is framework-agnostic and provides two interfaces:
    - has_permission(): Returns boolean for conditional checks
    - require_permission(): Raises exception for enforcement
    """

    def __init__(self, permission_repo: IPermissionRepository):
        """
        Initialize PermissionService with permission repository.

        Args:
            permission_repo: Permission repository implementation
        """
        self.permission_repo = permission_repo

    def has_permission(self, user_id: int, action: str, resource: str) -> bool:
        """
        Check if user has specific permission.

        Use this method when you need conditional logic:
            if service.has_permission(user_id, "read", "user"):
                # do something

        Args:
            user_id: User ID
            action: Action name (e.g., 'create', 'read', 'update', 'delete')
            resource: Resource name (e.g., 'user', 'hospital', 'queue_count')

        Returns:
            True if user has permission, False otherwise
        """
        permission_key = f"{action}:{resource}"
        user_permissions = self.permission_repo.get_user_permissions(user_id)
        return permission_key in user_permissions

    def require_permission(self, user_id: int, action: str, resource: str) -> None:
        """
        Require user to have specific permission.

        Use this method when you want to enforce permission:
            service.require_permission(user_id, "delete", "user")
            # Will raise PermissionDenied if user doesn't have permission

        Args:
            user_id: User ID
            action: Action name
            resource: Resource name

        Raises:
            PermissionDenied: If user doesn't have permission
        """
        if not self.has_permission(user_id, action, resource):
            raise PermissionDenied(f"Permission denied: {action}:{resource}")

    def get_all_permissions(self, user_id: int) -> set[str]:
        """
        Get all permissions for a user.

        Useful for debugging or displaying user capabilities.

        Args:
            user_id: User ID

        Returns:
            Set of permission keys (e.g., {"read:user", "create:hospital"})
        """
        return self.permission_repo.get_user_permissions(user_id)
