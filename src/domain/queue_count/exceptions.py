"""
Queue count domain exceptions.

This module contains custom exceptions for the queue count domain.
These exceptions are raised by the service layer and handled by
the application layer to return appropriate HTTP responses.
"""


class QueueCountException(Exception):
    """Base exception for queue count domain errors."""
    pass


class QueueCountNotFound(QueueCountException):
    """Raised when a queue count record is not found."""
    pass
