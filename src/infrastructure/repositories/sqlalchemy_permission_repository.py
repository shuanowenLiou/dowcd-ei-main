from typing import Set
from time import time
from sqlalchemy import text
from sqlalchemy.orm import Session
from src.db.models import Permission, RolePermission


class SQLAlchemyPermissionRepository:
    """
    Permission repository implementation using SQLAlchemy with caching.

    This class implements the IPermissionRepository protocol defined in the domain layer.
    It includes an in-memory cache with TTL to reduce database queries.
    """

    def __init__(self, db: Session, cache_ttl: int = 600):
        """
        Initialize repository with database session and cache TTL.

        Args:
            db: SQLAlchemy Session instance
            cache_ttl: Cache time-to-live in seconds (default: 600 = 10 minutes)
        """
        self.db = db
        self.cache_ttl = cache_ttl
        self._cache: dict[int, tuple[float, Set[str]]] = {}

    def get_user_permissions(self, user_id: int) -> Set[str]:
        """
        Get all permissions for a user (cached).

        The cache is checked first. If cache is expired or missing,
        permissions are loaded from database and cache is updated.

        Args:
            user_id: User ID

        Returns:
            Set of permission keys in format "action:resource"
            Example: {"read:user", "create:hospital", "delete:queue_count"}
        """
        current_time = time()

        # Check cache
        if user_id in self._cache:
            expiry, permissions = self._cache[user_id]
            if expiry > current_time:
                return permissions

        # Load from database
        permissions = self._load_permissions(user_id)

        # Update cache
        self._cache[user_id] = (current_time + self.cache_ttl, permissions)

        return permissions

    def _load_permissions(self, user_id: int) -> Set[str]:
        """
        Load permissions from database.

        This method executes a SQL query that:
        1. Joins user_roles, roles, role_permissions, and permissions tables
        2. Aggregates all permissions for the user
        3. Returns permission keys in "action:resource" format

        Args:
            user_id: User ID

        Returns:
            Set of permission keys
        """
        query = text("""
            SELECT DISTINCT (permissions.action || ':' || permissions.resource)
            FROM user_roles
            JOIN roles ON roles.id = user_roles.role_id
            JOIN role_permissions ON role_permissions.role_id = roles.id
            JOIN permissions ON permissions.id = role_permissions.permission_id
            WHERE user_roles.user_id = :user_id
        """)

        result = self.db.execute(query, {"user_id": user_id})
        return {row[0] for row in result}

    def invalidate_cache(self, user_id: int) -> None:
        """
        Invalidate permission cache for a specific user.

        This should be called when:
        - User's roles are changed
        - Role's permissions are changed
        - User is deleted

        Args:
            user_id: User ID
        """
        if user_id in self._cache:
            del self._cache[user_id]

    def get_or_create(self, resource: str, action: str) -> Permission:
        """
        Get permission by resource and action, or create if not exists.

        This method is idempotent - calling it multiple times with
        the same resource and action will not create duplicates due to
        unique constraint on (resource, action).

        Args:
            resource: Resource name (e.g., 'user', 'hospital')
            action: Action name (e.g., 'read', 'create', 'delete')

        Returns:
            Permission object (existing or newly created)
        """
        # Try to find existing permission
        permission = (
            self.db.query(Permission)
            .filter(Permission.resource == resource, Permission.action == action)
            .first()
        )

        if permission:
            return permission

        # Create new permission
        permission = Permission(resource=resource, action=action)
        self.db.add(permission)
        self.db.commit()
        self.db.refresh(permission)
        return permission

    def assign_to_role(self, permission_id: int, role_id: int) -> None:
        """
        Assign permission to role.

        Creates a role_permission association in the database.
        This operation is idempotent - will not create duplicates.

        Args:
            permission_id: Permission ID
            role_id: Role ID
        """
        # Check if association already exists
        existing = (
            self.db.query(RolePermission)
            .filter(
                RolePermission.role_id == role_id,
                RolePermission.permission_id == permission_id
            )
            .first()
        )

        if existing:
            return  # Already associated

        # Create association
        role_permission = RolePermission(role_id=role_id, permission_id=permission_id)
        self.db.add(role_permission)
        self.db.commit()
