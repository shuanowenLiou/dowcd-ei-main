from src.domain.auth.repositories.user import IUserRepository
from src.domain.auth.exceptions import InvalidToken, UserNotFound
from src.infrastructure.security import decode_access_token


class AuthService:
    """
    Authentication service containing pure business logic.

    This service is framework-agnostic and can be used in:
    - FastAPI web applications
    - CLI tools
    - Background tasks
    - Tests (easily mockable)
    """

    def __init__(self, user_repo: IUserRepository):
        """
        Initialize AuthService with user repository.

        Args:
            user_repo: User repository implementation
        """
        self.user_repo = user_repo

    def extract_token_from_header(self, auth_header: str) -> str:
        """
        Extract Bearer token from Authorization header.

        Args:
            auth_header: Authorization header value

        Returns:
            JWT token string

        Raises:
            InvalidToken: If header is missing or malformed
        """
        if not auth_header.startswith("Bearer "):
            raise InvalidToken("Missing or invalid Bearer token")

        return auth_header.split(" ", 1)[1]

    def authenticate_token(self, token: str) -> int:
        """
        Authenticate JWT token and return user ID.

        This method:
        1. Decodes the JWT token
        2. Extracts user ID from token claims
        3. Verifies user exists in database

        Args:
            token: JWT token string

        Returns:
            User ID from token

        Raises:
            InvalidToken: If token is malformed
            TokenExpired: If token has expired
            UserNotFound: If user doesn't exist in database
        """
        # Decode token (may raise TokenExpired or InvalidToken)
        claims = decode_access_token(token)
        user_id = int(claims["sub"])

        # Verify user exists
        if not self.user_repo.exists(user_id):
            raise UserNotFound(f"User {user_id} not found")

        return user_id