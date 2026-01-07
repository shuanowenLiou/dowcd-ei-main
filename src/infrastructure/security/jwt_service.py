"""
JWT token generation and validation service.

This module provides JWT (JSON Web Token) functionality for authentication.
It handles token creation and verification using the PyJWT library.

Functions:
    issue_access_token: Generate a new JWT access token
    decode_access_token: Decode and validate a JWT token

Raises:
    TokenExpired: When the token has expired (Domain exception)
    InvalidToken: When the token is invalid or malformed (Domain exception)

Note:
    This module is part of the Infrastructure layer. It raises Domain exceptions
    (TokenExpired, InvalidToken) to decouple the business logic from the JWT
    implementation details.
"""

import time
import uuid
import jwt
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError, DecodeError
from src.config.settings import Settings
from src.domain.auth.exceptions import TokenExpired, InvalidToken

# Load JWT configuration from settings
_settings = Settings()
JWT_SECRET = _settings.JWT_SECRET.get_secret_value()
JWT_ALG = "HS256"
ISSUER = _settings.JWT_ISSUER
AUDIENCE = _settings.JWT_AUDIENCE


def issue_access_token(user_id: int, ttl_seconds: int = 900) -> str:
    """
    Generate a JWT access token for a user.

    Args:
        user_id: The user ID to encode in the token
        ttl_seconds: Time-to-live in seconds (default: 900 = 15 minutes)

    Returns:
        Encoded JWT token string

    Example:
        >>> token = issue_access_token(user_id=123, ttl_seconds=3600)
        >>> print(token[:20])
        eyJhbGciOiJIUzI1NiIs...
    """
    now = int(time.time())
    payload = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "sub": str(user_id),
        "iat": now,
        "exp": now + ttl_seconds,
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def decode_access_token(token: str) -> dict:
    """
    Decode and validate a JWT access token.

    Args:
        token: The JWT token string to decode

    Returns:
        Dictionary containing the decoded token payload with keys:
        - iss: Issuer
        - aud: Audience
        - sub: Subject (user ID as string)
        - iat: Issued at timestamp
        - exp: Expiration timestamp
        - jti: JWT ID (unique identifier)

    Raises:
        TokenExpired: When the token has expired
        InvalidToken: When the token format is invalid or signature verification fails

    Example:
        >>> payload = decode_access_token(token)
        >>> user_id = int(payload['sub'])
        >>> print(user_id)
        123
    """
    try:
        return jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALG],
            audience=AUDIENCE,
            issuer=ISSUER,
            options={"require": ["exp", "iat", "iss", "aud", "sub", "jti"]}
        )
    except ExpiredSignatureError as e:
        raise TokenExpired("Token has expired") from e
    except (InvalidTokenError, DecodeError) as e:
        raise InvalidToken("Invalid token format or signature") from e
