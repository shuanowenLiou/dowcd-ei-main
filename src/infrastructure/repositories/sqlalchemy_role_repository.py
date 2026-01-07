from typing import Optional
from sqlalchemy.orm import Session
from src.db.models import Role, UserRole


class SQLAlchemyRoleRepository:
    """
    Role repository implementation using SQLAlchemy.

    This class implements the IRoleRepository protocol defined in the domain layer.
    It encapsulates all SQLAlchemy-specific query logic for Role entities.
    """

    def __init__(self, db: Session):
        """
        Initialize repository with database session.

        Args:
            db: SQLAlchemy Session instance
        """
        self.db = db

    def get_by_name(self, name: str) -> Optional[Role]:
        """
        Get role by name.

        Args:
            name: Role name (e.g., 'admin', 'viewer')

        Returns:
            Role object if found, None otherwise
        """
        return self.db.query(Role).filter(Role.name == name).first()

    def get_by_id(self, role_id: int) -> Optional[Role]:
        """
        Get role by ID.

        Args:
            role_id: Role ID

        Returns:
            Role object if found, None otherwise
        """
        return self.db.query(Role).filter(Role.id == role_id).first()

    def assign_to_user(self, user_id: int, role_id: int) -> None:
        """
        Assign role to user.

        Creates a user_role association in the database.
        This operation is committed immediately.

        Args:
            user_id: User ID
            role_id: Role ID
        """
        user_role = UserRole(user_id=user_id, role_id=role_id)
        self.db.add(user_role)
        self.db.commit()

    def get_or_create(self, name: str) -> Role:
        """
        Get role by name, or create if not exists.

        This method is idempotent - calling it multiple times with
        the same name will not create duplicates due to unique constraint.

        Args:
            name: Role name (e.g., 'admin', 'viewer')

        Returns:
            Role object (existing or newly created)
        """
        role = self.get_by_name(name)
        if role:
            return role

        # Create new role
        role = Role(name=name)
        self.db.add(role)
        self.db.commit()
        self.db.refresh(role)
        return role
