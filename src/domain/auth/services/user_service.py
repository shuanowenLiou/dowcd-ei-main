"""
User business logic service.

This service encapsulates all user-related business operations including
registration and user information retrieval.
"""

from dataclasses import dataclass
from typing import Optional
from src.db.models import User
from src.domain.auth.repositories.user import IUserRepository
from src.domain.auth.repositories.role import IRoleRepository
from src.domain.auth.exceptions import UserAlreadyExists, UserNotFound


@dataclass
class UserWithRoles:
    """DTO for user information with roles."""

    id: int
    account: str
    hospital_id: Optional[int]
    roles: list[str]

    def to_dict(self) -> dict:
        """Convert to dictionary for API response."""
        return {
            "id": self.id,
            "account": self.account,
            "hospital_id": self.hospital_id,
            "roles": self.roles,
        }


class UserService:
    """
    User domain service.

    Handles user-related business logic including registration and
    information retrieval with roles.
    """

    def __init__(
        self,
        user_repo: IUserRepository,
        role_repo: IRoleRepository,
        hash_password_fn,  # Callable[[str], str]
    ):
        """
        Initialize UserService with dependencies.

        Args:
            user_repo: User repository implementation
            role_repo: Role repository implementation
            hash_password_fn: Function to hash passwords (from auth.hasher)
        """
        self.user_repo = user_repo
        self.role_repo = role_repo
        self.hash_password = hash_password_fn

    def register(
        self,
        account: str,
        password: str,
        hospital_id: Optional[int] = None,
        role_id: Optional[int] = None
    ) -> User:
        """
        Register a new user with role assignment.

        Business rules:
        1. Account must be unique
        2. Password is hashed before storage
        3. Default role is "viewer" if role_id not provided
        4. User and role assignment are created atomically
        5. Role/hospital_id validation:
           - admin: hospital_id must be None
           - case_manager: hospital_id is required
           - other roles: hospital_id is optional

        Args:
            account: User account name (must be unique)
            password: Plain text password (will be hashed)
            hospital_id: Optional hospital ID (required for case_manager, must be None for admin)
            role_id: Role ID to assign (default: viewer role)

        Returns:
            Created User object

        Raises:
            UserAlreadyExists: If account already exists
            ValueError: If role/hospital_id combination is invalid
            RuntimeError: If role does not exist (system error)
        """
        # Check if user exists
        existing = self.user_repo.get_by_account(account)
        if existing:
            raise UserAlreadyExists(f"Account '{account}' already exists")

        # Get role (default to viewer if not specified)
        if role_id is None:
            role = self.role_repo.get_by_name("viewer")
            if not role:
                raise RuntimeError("System error: Viewer role not found. Please run RBAC seed.")
        else:
            role = self.role_repo.get_by_id(role_id)
            if not role:
                raise ValueError(f"Role with id {role_id} not found")

        # Validate role/hospital_id combination
        if role.name == "admin":
            if hospital_id is not None:
                raise ValueError("admin role cannot have hospital_id (must be None)")
        elif role.name == "case_manager":
            if hospital_id is None:
                raise ValueError("case_manager role requires hospital_id")

        # Create user with hashed password
        hashed_password = self.hash_password(password)
        user = self.user_repo.create(account, hashed_password, hospital_id)

        # Assign role
        self.role_repo.assign_to_user(user.id, role.id)

        return user

    def get_with_roles(self, user_id: int) -> UserWithRoles:
        """
        Get user information with roles.

        Uses Repository's get_with_roles() to prevent N+1 queries.

        Args:
            user_id: User ID

        Returns:
            UserWithRoles DTO

        Raises:
            UserNotFound: If user does not exist
        """
        user = self.user_repo.get_with_roles(user_id)

        if not user:
            raise UserNotFound(f"User {user_id} not found")

        # Extract role names from eagerly loaded relationships
        roles = [ur.role.name for ur in user.user_roles]

        return UserWithRoles(
            id=user.id,
            account=user.account,
            hospital_id=user.hospital_id,
            roles=roles,
        )
