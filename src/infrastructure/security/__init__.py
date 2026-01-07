"""
Security infrastructure module.

This module contains security-related infrastructure implementations including:
- Password hashing and verification
- JWT token generation and validation
- Other security utilities

These are technical implementation details that should not contain business logic.
"""

from .password_hasher import hash_password, verify_password
from .jwt_service import issue_access_token, decode_access_token
from .exceptions import (
    PasswordHashError,
    PasswordHashingError,
    PasswordVerificationError,
    InvalidPasswordError,
)

__all__ = [
    # Password functions
    "hash_password",
    "verify_password",
    # JWT functions
    "issue_access_token",
    "decode_access_token",
    # Exceptions
    "PasswordHashError",
    "PasswordHashingError",
    "PasswordVerificationError",
    "InvalidPasswordError",
]
