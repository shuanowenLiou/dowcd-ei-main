"""
Security infrastructure exceptions.

This module defines technical exceptions related to security operations
such as password hashing and verification. These are infrastructure-level
exceptions, not business domain exceptions.

For business-level authentication exceptions, see:
    src.domain.auth.exceptions
"""


class PasswordHashError(Exception):
    """Base exception for password hashing related errors."""
    pass


class PasswordHashingError(PasswordHashError):
    """Exception raised when password hashing fails."""
    pass


class PasswordVerificationError(PasswordHashError):
    """Exception raised when password verification process fails (not password mismatch)."""
    pass


class InvalidPasswordError(PasswordHashError):
    """Exception raised when password input is invalid (empty, wrong type, etc)."""
    pass
