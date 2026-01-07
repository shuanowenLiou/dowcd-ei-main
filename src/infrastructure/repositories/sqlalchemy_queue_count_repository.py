"""
SQLAlchemy implementation of queue count repository.

This module provides the concrete implementation of IQueueCountRepository
using SQLAlchemy ORM.
"""

from datetime import datetime, timezone
from sqlalchemy.orm import Session
from src.db.models import QueueCount


class SQLAlchemyQueueCountRepository:
    """
    SQLAlchemy implementation of queue count repository.

    Uses SQLAlchemy ORM for database operations. All operations use
    flush() instead of commit() to allow transaction management at
    higher levels.
    """

    def __init__(self, db: Session):
        """
        Initialize repository with database session.

        Args:
            db: SQLAlchemy database session
        """
        self.db = db

    def get_by_id(self, queue_count_id: int) -> QueueCount | None:
        """
        Get a queue count by ID.

        Args:
            queue_count_id: The queue count ID

        Returns:
            QueueCount object if found, None otherwise
        """
        return self.db.query(QueueCount).filter(QueueCount.id == queue_count_id).first()

    def get_by_hospital_id(self, hospital_id: int) -> list[QueueCount]:
        """
        Get all queue counts for a specific hospital.

        Args:
            hospital_id: The hospital ID

        Returns:
            List of QueueCount objects for the hospital, ordered by updated_at desc
        """
        return (
            self.db.query(QueueCount)
            .filter(QueueCount.hospital_id == hospital_id)
            .order_by(QueueCount.updated_at.desc())
            .all()
        )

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
        now = datetime.now(timezone.utc)
        queue_count = QueueCount(
            hospital_id=hospital_id,
            user_id=user_id,
            count=count,
            created_at=now,
            updated_at=now
        )
        self.db.add(queue_count)
        self.db.flush()
        return queue_count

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
        queue_count = self.get_by_id(queue_count_id)
        if not queue_count:
            raise ValueError(f"Queue count with id {queue_count_id} not found")

        queue_count.count = count
        queue_count.updated_at = datetime.now(timezone.utc)
        self.db.flush()
        return queue_count

    def delete(self, queue_count_id: int) -> None:
        """
        Delete a queue count record.

        Args:
            queue_count_id: The queue count ID to delete

        Raises:
            ValueError: If queue count not found
        """
        queue_count = self.get_by_id(queue_count_id)
        if not queue_count:
            raise ValueError(f"Queue count with id {queue_count_id} not found")

        self.db.delete(queue_count)
        self.db.flush()
