import logging
from fastapi import Request, HTTPException, Depends
from sqlalchemy.orm import Session

from src.db.dependencies import get_session
from src.db.models import User
from src.infrastructure.repositories import (
    SQLAlchemyUserRepository,
    SQLAlchemyPermissionRepository,
    SQLAlchemyRoleRepository,
    SQLAlchemyRefreshTokenRepository,
    SQLAlchemyHospitalRepository,
    SQLAlchemyLatestQueueCountRepository,
    SQLAlchemyQueueCountRepository,
)
from src.domain.auth.services import (
    AuthService,
    PermissionService,
    UserService,
    TokenService,
)
from src.domain.hospital.services import HospitalService
from src.domain.queue_count.services import LatestQueueCountService, QueueCountService
from src.domain.auth.exceptions import (
    InvalidToken,
    TokenExpired,
    UserNotFound,
    PermissionDenied,
)

logger = logging.getLogger(__name__)


# ============================================================================
# Factory Functions - Create service instances with dependencies
# ============================================================================

def get_auth_service(db: Session = Depends(get_session)) -> AuthService:
    """
    Create AuthService instance with dependencies.

    This factory function:
    1. Creates a UserRepository with the database session
    2. Injects the repository into AuthService
    3. Returns the configured service

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        Configured AuthService instance
    """
    user_repo = SQLAlchemyUserRepository(db)
    return AuthService(user_repo)


def get_permission_service(db: Session = Depends(get_session)) -> PermissionService:
    """
    Create PermissionService instance with dependencies.

    This factory function:
    1. Creates a PermissionRepository with the database session
    2. Injects the repository into PermissionService
    3. Returns the configured service

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        Configured PermissionService instance
    """
    permission_repo = SQLAlchemyPermissionRepository(db)
    return PermissionService(permission_repo)


def get_user_service(db: Session = Depends(get_session)) -> UserService:
    """
    Create UserService instance with dependencies.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        Configured UserService instance
    """
    from src.infrastructure.security import hash_password

    user_repo = SQLAlchemyUserRepository(db)
    role_repo = SQLAlchemyRoleRepository(db)
    return UserService(user_repo, role_repo, hash_password)


def get_token_service(db: Session = Depends(get_session)) -> TokenService:
    """
    Create TokenService instance with dependencies.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        Configured TokenService instance
    """
    from src.infrastructure.security import verify_password, issue_access_token

    user_repo = SQLAlchemyUserRepository(db)
    refresh_token_repo = SQLAlchemyRefreshTokenRepository(db)
    return TokenService(user_repo, refresh_token_repo, verify_password, issue_access_token)


def get_hospital_service(db: Session = Depends(get_session)) -> HospitalService:
    """
    Create HospitalService instance with dependencies.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        Configured HospitalService instance
    """
    hospital_repo = SQLAlchemyHospitalRepository(db)
    return HospitalService(hospital_repo)


def get_latest_queue_count_service(db: Session = Depends(get_session)) -> LatestQueueCountService:
    """
    Create LatestQueueCountService instance with dependencies.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        Configured LatestQueueCountService instance
    """
    latest_queue_count_repo = SQLAlchemyLatestQueueCountRepository(db)
    return LatestQueueCountService(latest_queue_count_repo)


def get_queue_count_service(db: Session = Depends(get_session)) -> QueueCountService:
    """
    Create QueueCountService instance with dependencies.

    Args:
        db: Database session (injected by FastAPI)

    Returns:
        Configured QueueCountService instance
    """
    queue_count_repo = SQLAlchemyQueueCountRepository(db)
    return QueueCountService(queue_count_repo)


# ============================================================================
# Authentication Dependencies
# ============================================================================

async def get_current_user_id(
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
) -> int:
    """
    Extract and validate user ID from JWT token.

    This dependency:
    1. Extracts metadata (IP, User-Agent) for logging
    2. Calls AuthService to validate token
    3. Logs authentication events (success/failure)
    4. Converts domain exceptions to HTTP exceptions

    Args:
        request: FastAPI Request object
        auth_service: AuthService instance (injected)

    Returns:
        User ID from validated token

    Raises:
        HTTPException(401): If authentication fails
    """
    # Extract metadata for logging
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("User-Agent", "unknown")
    auth_header = request.headers.get("Authorization", "")

    try:
        # Extract token
        token = auth_service.extract_token_from_header(auth_header)

        # Authenticate
        user_id = auth_service.authenticate_token(token)

        # Log success
        logger.info(f"Auth success - User: {user_id}, IP: {client_ip}")

        return user_id

    except (InvalidToken, TokenExpired, UserNotFound) as e:
        # Log failure
        logger.warning(f"{type(e).__name__}: {str(e)} - IP: {client_ip}, UA: {user_agent}")
        raise HTTPException(status_code=401, detail=str(e))


async def get_current_user(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_session)
) -> User:
    """
    Get current authenticated user object.

    This dependency builds on get_current_user_id() and fetches
    the full User object from database.

    Args:
        user_id: User ID (injected from get_current_user_id)
        db: Database session (injected)

    Returns:
        User object from database

    Raises:
        HTTPException(401): If user not found
    """
    user_repo = SQLAlchemyUserRepository(db)
    user = user_repo.get_by_id(user_id)

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


# ============================================================================
# Authorization Dependencies
# ============================================================================

def require_permission(action: str, resource: str):
    """
    Dependency factory for permission checking.

    This factory creates a dependency that:
    1. Validates user authentication (via get_current_user_id)
    2. Checks if user has required permission
    3. Returns user_id if permission granted
    4. Raises 403 if permission denied

    Usage:
        @router.post("/admin/users")
        async def create_user(
            user_id: int = Depends(require_permission("create", "user"))
        ):
            # user_id is available here
            ...

    Args:
        action: Action name (e.g., 'create', 'read', 'update', 'delete')
        resource: Resource name (e.g., 'user', 'hospital', 'queue_count')

    Returns:
        Dependency function that returns user_id

    Raises:
        HTTPException(403): If permission denied
    """
    async def permission_checker(
        user_id: int = Depends(get_current_user_id),
        permission_service: PermissionService = Depends(get_permission_service)
    ) -> int:
        try:
            permission_service.require_permission(user_id, action, resource)
            return user_id
        except PermissionDenied as e:
            raise HTTPException(status_code=403, detail=str(e))

    return permission_checker


def require_permission_with_user(action: str, resource: str):
    """
    Dependency factory for permission checking with user object.

    Use this when you need the full User object in the endpoint.
    Note: This performs an additional database query compared to
    require_permission(), so only use it when necessary.

    Usage:
        @router.post("/admin/users")
        async def create_user(
            current_user: User = Depends(require_permission_with_user("create", "user"))
        ):
            # current_user (User object) is available here
            ...

    Args:
        action: Action name
        resource: Resource name

    Returns:
        Dependency function that returns User object

    Raises:
        HTTPException(403): If permission denied
    """
    async def permission_checker(
        user: User = Depends(get_current_user),
        permission_service: PermissionService = Depends(get_permission_service)
    ) -> User:
        try:
            permission_service.require_permission(user.id, action, resource)
            return user
        except PermissionDenied as e:
            raise HTTPException(status_code=403, detail=str(e))

    return permission_checker
