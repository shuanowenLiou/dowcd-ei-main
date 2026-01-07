"""
Queue count repository interface.

This module defines the repository interface for queue count operations.
Implementation should be provided by the infrastructure layer.
"""

from typing import Protocol
from src.db.models import QueueCount


class IQueueCountRepository(Protocol):
    """
    Queue count repository interface.

    Defines the contract for queue count data access operations.
    """

    def get_by_id(self, queue_count_id: int) -> QueueCount | None:
        """
        Get a queue count by ID.

        Args:
            queue_count_id: The queue count ID

        Returns:
            QueueCount object if found, None otherwise
        """
        ...

    def get_by_hospital_id(self, hospital_id: int) -> list[QueueCount]:
        """
        Get all queue counts for a specific hospital.

        Args:
            hospital_id: The hospital ID

        Returns:
            List of QueueCount objects for the hospital
        """
        ...

    def create(self, hospital_id: int, user_id: int, count: int) -> QueueCount:
        """
        Create a new queue count record.

        Args:
            hospital_id: The hospital ID
            user_id: The user ID who created the record
            count: The queue count value

        Returns:
            Created QueueCount object
        """
        ...

    def update(self, queue_count_id: int, count: int) -> QueueCount:
        """
        Update an existing queue count record.

        Args:
            queue_count_id: The queue count ID to update
            count: The new count value

        Returns:
            Updated QueueCount object

        Raises:
            ValueError: If queue count not found
        """
        ...

    def delete(self, queue_count_id: int) -> None:
        """
        Delete a queue count record.

        Args:
            queue_count_id: The queue count ID to delete

        Raises:
            ValueError: If queue count not found
        """
        ...
