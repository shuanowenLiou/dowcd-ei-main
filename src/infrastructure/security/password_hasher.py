"""
Password hashing and verification using Argon2.

This module provides secure password hashing and verification functionality
using the Argon2 algorithm. It is part of the Infrastructure layer and
handles the technical details of password security.

Functions:
    hash_password: Hash a plain text password
    verify_password: Verify a password against a stored hash

For exceptions, see:
    src.infrastructure.security.exceptions
"""

import logging
from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError,
    HashingError
)
from .exceptions import (
    InvalidPasswordError,
    PasswordHashingError,
    PasswordVerificationError,
)

logger = logging.getLogger(__name__)
hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """
    Hash a password using Argon2.

    Args:
        password: Plain text password to hash

    Returns:
        Hashed password string

    Raises:
        InvalidPasswordError: When password is empty or invalid type
        PasswordHashingError: When hashing process fails
    """
    if not password or not isinstance(password, str):
        logger.error("Invalid password input")
        raise InvalidPasswordError("Password must be a non-empty string")

    if len(password.strip()) == 0:
        logger.error("Empty password provided")
        raise InvalidPasswordError("Password cannot be empty or whitespace only")

    try:
        return hasher.hash(password)
    except HashingError as e:
        logger.error(f"Password hashing failed: {e}")
        raise PasswordHashingError(f"Failed to hash password: {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error during password hashing: {e}")
        raise PasswordHashingError(f"Unexpected hashing error: {e}") from e


def verify_password(stored_hash: str, password: str) -> bool:
    """
    Verify a password against a stored hash.

    Args:
        stored_hash: The stored password hash
        password: Plain text password to verify

    Returns:
        True if password matches, False if it doesn't

    Raises:
        InvalidPasswordError: When input parameters are invalid
        PasswordVerificationError: When verification process fails (not password mismatch)
    """
    if not stored_hash or not isinstance(stored_hash, str):
        logger.error("Invalid hash input")
        raise InvalidPasswordError("Hash must be a non-empty string")

    if not password or not isinstance(password, str):
        logger.error("Invalid password input")
        raise InvalidPasswordError("Password must be a non-empty string")

    try:
        hasher.verify(stored_hash, password)
        return True
    except VerifyMismatchError:
        # Password mismatch is a normal case, not an error
        return False
    except (InvalidHashError, VerificationError) as e:
        logger.error(f"Password verification failed: {e}")
        raise PasswordVerificationError(f"Invalid hash format or verification error: {e}") from e
    except Exception as e:
        logger.error(f"Unexpected error during password verification: {e}")
        raise PasswordVerificationError(f"Unexpected verification error: {e}") from e
