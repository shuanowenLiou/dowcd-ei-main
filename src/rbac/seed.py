"""
RBAC Seed Script using Repository Pattern.

This module seeds the database with default roles, permissions,
and role-permission associations.
"""

from src.db.dependencies import get_session
from src.infrastructure.repositories import (
    SQLAlchemyRoleRepository,
    SQLAlchemyPermissionRepository
)

# Role definitions
ROLES = ["admin", "case_manager", "gov_staff", "viewer"]

# Permission definitions (resource, action)
VIEW_USER_PERMISSIONS = [("user", "read")]
EDIT_USER_PERMISSIONS = [("user", "create"), ("user", "update"), ("user", "delete")]
VIEW_HOSPITAL_PERMISSIONS = [("hospital", "read")]
EDIT_HOSPITAL_PERMISSIONS = [("hospital", "create"), ("hospital", "update"), ("hospital", "delete")]
VIEW_QUEUE_COUNT_PERMISSIONS = [("queue_count", "read")]
EDIT_QUEUE_COUNT_PERMISSIONS = [("queue_count", "create"), ("queue_count", "update"), ("queue_count", "delete")]
CASE_MANAGER_QUEUE_COUNT_PERMISSIONS = [("queue_count", "create"), ("queue_count", "update")]

# All permissions
PERMISSIONS: list[tuple[str, str]] = [
    *VIEW_USER_PERMISSIONS, *EDIT_USER_PERMISSIONS,
    *VIEW_HOSPITAL_PERMISSIONS, *EDIT_HOSPITAL_PERMISSIONS,
    *VIEW_QUEUE_COUNT_PERMISSIONS, *EDIT_QUEUE_COUNT_PERMISSIONS
]

# Role-Permission mappings
ROLE_PERMISSIONS: dict[str, list[tuple[str, str]]] = {
    "admin": PERMISSIONS,
    "case_manager": [
        *VIEW_USER_PERMISSIONS,
        *VIEW_HOSPITAL_PERMISSIONS,
        *VIEW_QUEUE_COUNT_PERMISSIONS,
        *CASE_MANAGER_QUEUE_COUNT_PERMISSIONS,
    ],
    "gov_staff": [
        *VIEW_USER_PERMISSIONS,
        *VIEW_HOSPITAL_PERMISSIONS,
        *VIEW_QUEUE_COUNT_PERMISSIONS,
    ],
    "viewer": [
        *VIEW_HOSPITAL_PERMISSIONS,
        *VIEW_QUEUE_COUNT_PERMISSIONS,
    ],
}

def seed():
    """
    Seed database with RBAC data using Repository pattern.

    This function:
    1. Creates all roles (idempotent)
    2. Creates all permissions (idempotent)
    3. Assigns permissions to roles (idempotent)
    """
    # Get database session
    db = next(get_session())

    try:
        role_repo = SQLAlchemyRoleRepository(db)
        perm_repo = SQLAlchemyPermissionRepository(db)

        # Step 1: Create all roles
        print("Creating roles...")
        roles = {}
        for role_name in ROLES:
            role = role_repo.get_or_create(role_name)
            roles[role_name] = role
            print(f"  ✓ Role: {role_name} (ID: {role.id})")

        # Step 2: Create all permissions
        print("\nCreating permissions...")
        permissions = {}
        for resource, action in PERMISSIONS:
            permission = perm_repo.get_or_create(resource, action)
            permissions[(resource, action)] = permission
            print(f"  ✓ Permission: {action}:{resource} (ID: {permission.id})")

        # Step 3: Assign permissions to roles
        print("\nAssigning permissions to roles...")
        for role_name, perms_for_role in ROLE_PERMISSIONS.items():
            role = roles[role_name]
            print(f"  Role: {role_name}")

            # Clear existing permissions for this role
            from src.db.models import RolePermission
            db.query(RolePermission).filter(RolePermission.role_id == role.id).delete()
            db.commit()

            # Assign new permissions
            for resource, action in perms_for_role:
                permission = permissions[(resource, action)]
                perm_repo.assign_to_role(permission.id, role.id)
                print(f"    ✓ {action}:{resource}")

    finally:
        db.close()

if __name__ == "__main__":
    seed()
    print("RBAC seed done.")
