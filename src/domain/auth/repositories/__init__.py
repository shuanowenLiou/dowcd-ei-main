"""Repository interfaces for auth domain."""

from src.domain.auth.repositories.user import IUserRepository
from src.domain.auth.repositories.permission import IPermissionRepository

__all__ = [
    "IUserRepository",
    "IPermissionRepository",
]