"""
Application layer exception handlers.

This module contains exception handlers that convert Domain exceptions
to HTTP responses. It acts as an adapter between the Domain layer and
the API layer, following Clean Architecture principles.
"""

import logging
from fastapi import Request
from fastapi.responses import JSONResponse
from src.domain.auth.exceptions import (
    AuthException,
    TokenExpired,
    InvalidToken,
    InvalidCredentials,
    UserNotFound,
    UserAlreadyExists,
    InvalidRefreshToken,
    PermissionDenied,
)
from src.domain.hospital.exceptions import HospitalException, HospitalNotFound
from src.domain.queue_count.exceptions import QueueCountException, QueueCountNotFound

logger = logging.getLogger(__name__)


async def auth_exception_handler(request: Request, exc: AuthException) -> JSONResponse:
    """
    Handle authentication-related exceptions.

    This handler catches all AuthException subclasses and converts them
    to appropriate HTTP responses. It also logs security-relevant events.

    Args:
        request: FastAPI Request object (required by FastAPI signature)
        exc: The authentication exception that was raised

    Returns:
        JSONResponse with appropriate status code and error detail
    """
    status_code = 500
    detail = str(exc)

    # Map exception types to HTTP status codes
    if isinstance(exc, (TokenExpired, InvalidToken, InvalidCredentials, InvalidRefreshToken)):
        status_code = 401
    elif isinstance(exc, PermissionDenied):
        status_code = 403
    elif isinstance(exc, UserNotFound):
        status_code = 404
    elif isinstance(exc, UserAlreadyExists):
        status_code = 409

    # Log security-relevant events
    if isinstance(exc, (InvalidCredentials, PermissionDenied)):
        logger.warning(
            f"{exc.__class__.__name__} - Path: {request.url.path}, "
            f"IP: {request.client.host if request.client else 'unknown'}"
        )

    return JSONResponse(
        status_code=status_code,
        content={"detail": detail}
    )


async def hospital_exception_handler(request: Request, exc: HospitalException) -> JSONResponse:
    """
    Handle hospital-related exceptions.

    This handler catches all HospitalException subclasses and converts them
    to appropriate HTTP responses.

    Args:
        request: FastAPI Request object (required by FastAPI signature)
        exc: The hospital exception that was raised

    Returns:
        JSONResponse with appropriate status code and error detail
    """
    status_code = 500
    detail = str(exc)

    # Map exception types to HTTP status codes
    if isinstance(exc, HospitalNotFound):
        status_code = 404

    return JSONResponse(
        status_code=status_code,
        content={"detail": detail}
    )


async def queue_count_exception_handler(request: Request, exc: QueueCountException) -> JSONResponse:
    """
    Handle queue count-related exceptions.

    This handler catches all QueueCountException subclasses and converts them
    to appropriate HTTP responses.

    Args:
        request: FastAPI Request object (required by FastAPI signature)
        exc: The queue count exception that was raised

    Returns:
        JSONResponse with appropriate status code and error detail
    """
    status_code = 500
    detail = str(exc)

    # Map exception types to HTTP status codes
    if isinstance(exc, QueueCountNotFound):
        status_code = 404

    return JSONResponse(
        status_code=status_code,
        content={"detail": detail}
    )
