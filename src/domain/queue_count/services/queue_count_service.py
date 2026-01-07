"""
Queue count business logic service.

This service provides CRUD operations for queue counts with business logic
and permission handling.
"""

from src.db.models import QueueCount
from src.domain.queue_count.repositories.queue_count import IQueueCountRepository
from src.domain.queue_count.exceptions import QueueCountNotFound


class QueueCountService:
    """
    Queue count domain service.

    Handles business logic for queue count operations including
    CRUD operations and permission validation.
    """

    def __init__(self, queue_count_repo: IQueueCountRepository):
        """
        Initialize QueueCountService with dependencies.

        Args:
            queue_count_repo: Queue count repository implementation
        """
        self.queue_count_repo = queue_count_repo

    def get_by_id(self, queue_count_id: int) -> QueueCount:
        """
        Get a queue count by ID.

        Args:
            queue_count_id: The queue count ID

        Returns:
            QueueCount object

        Raises:
            QueueCountNotFound: If queue count not found
        """
        queue_count = self.queue_count_repo.get_by_id(queue_count_id)
        if not queue_count:
            raise QueueCountNotFound(f"Queue count with id {queue_count_id} not found")
        return queue_count

    def get_by_hospital_id(self, hospital_id: int) -> list[QueueCount]:
        """
        Get all queue counts for a specific hospital.

        Args:
            hospital_id: The hospital ID

        Returns:
            List of QueueCount objects for the hospital
        """
        return self.queue_count_repo.get_by_hospital_id(hospital_id)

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
        return self.queue_count_repo.create(hospital_id, user_id, count)

    def update(self, queue_count_id: int, count: int) -> QueueCount:
        """
        Update an existing queue count record.

        Args:
            queue_count_id: The queue count ID to update
            count: The new count value

        Returns:
            Updated QueueCount object

        Raises:
            QueueCountNotFound: If queue count not found
        """
        try:
            return self.queue_count_repo.update(queue_count_id, count)
        except ValueError as e:
            raise QueueCountNotFound(str(e))

    def delete(self, queue_count_id: int) -> None:
        """
        Delete a queue count record.

        Args:
            queue_count_id: The queue count ID to delete

        Raises:
            QueueCountNotFound: If queue count not found
        """
        try:
            self.queue_count_repo.delete(queue_count_id)
        except ValueError as e:
            raise QueueCountNotFound(str(e))
