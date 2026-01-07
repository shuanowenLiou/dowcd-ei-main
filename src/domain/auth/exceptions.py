class AuthException(Exception):
    """Base authentication exception."""
    pass


class TokenExpired(AuthException):
    """Token has expired."""
    pass


class InvalidToken(AuthException):
    """Token is invalid or malformed."""
    pass


class InvalidCredentials(AuthException):
    """Invalid username or password."""
    pass


class UserNotFound(AuthException):
    """User does not exist."""
    pass


class UserAlreadyExists(AuthException):
    """User already exists."""
    pass


class InvalidRefreshToken(AuthException):
    """Refresh token is invalid."""
    pass


class PermissionDenied(AuthException):
    """User does not have required permission."""
    pass
