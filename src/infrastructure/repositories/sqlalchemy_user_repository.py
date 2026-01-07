from typing import Optional
from sqlalchemy.orm import Session, joinedload
from src.db.models import User, UserRole


class SQLAlchemyUserRepository:
    """
    User repository implementation using SQLAlchemy.

    This class implements the IUserRepository protocol defined in the domain layer.
    It encapsulates all SQLAlchemy-specific query logic for User entities.
    """

    def __init__(self, db: Session):
        """
        Initialize repository with database session.

        Args:
            db: SQLAlchemy Session instance
        """
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User ID

        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_account(self, account: str) -> Optional[User]:
        """
        Get user by account name.

        Args:
            account: User account name

        Returns:
            User object if found, None otherwise
        """
        return self.db.query(User).filter(User.account == account).first()

    def exists(self, user_id: int) -> bool:
        """
        Check if user exists.

        This is more efficient than get_by_id() when you only need
        to check existence without fetching the full object.

        Args:
            user_id: User ID

        Returns:
            True if user exists, False otherwise
        """
        return self.db.query(
            self.db.query(User).filter(User.id == user_id).exists()
        ).scalar()

    def create(self, account: str, password_hash: str, hospital_id: Optional[int] = None) -> User:
        """
        Create a new user.

        Args:
            account: User account name (must be unique)
            password_hash: Hashed password
            hospital_id: Optional hospital ID

        Returns:
            Created User object with generated ID

        Note:
            This method flushes the session to get the user ID but does NOT commit.
            The caller is responsible for committing the transaction.
        """
        user = User(
            account=account,
            password=password_hash,
            hospital_id=hospital_id,
        )
        self.db.add(user)
        self.db.flush()  # Get user.id without committing
        return user

    def get_with_roles(self, user_id: int) -> Optional[User]:
        """
        Get user with roles eagerly loaded (避免 N+1).

        Uses SQLAlchemy's joinedload to fetch the user along with all
        associated roles in a single query. This prevents N+1 query problems
        when accessing user.user_roles[].role.name.

        Args:
            user_id: User ID

        Returns:
            User object with roles pre-loaded, None if not found
        """
        return (
            self.db.query(User)
            .options(joinedload(User.user_roles).joinedload(UserRole.role))
            .filter(User.id == user_id)
            .first()
        )
