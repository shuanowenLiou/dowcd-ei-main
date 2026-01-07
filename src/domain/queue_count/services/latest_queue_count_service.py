"""
Latest queue count business logic service.

This service provides read-only access to the latest queue counts
from the latest_queue_counts database view.
"""

from src.db.models import LatestQueueCount
from src.domain.queue_count.repositories.latest_queue_count import ILatestQueueCountRepository


class LatestQueueCountService:
    """
    Latest queue count domain service.

    Handles read-only operations for retrieving the most recent
    queue count for each hospital.
    """

    def __init__(self, latest_queue_count_repo: ILatestQueueCountRepository):
        """
        Initialize LatestQueueCountService with dependencies.

        Args:
            latest_queue_count_repo: Latest queue count repository implementation
        """
        self.latest_queue_count_repo = latest_queue_count_repo

    def get_all_latest_queue_counts(self) -> list[LatestQueueCount]:
        """
        Get all latest queue counts (one per hospital).

        Returns:
            List of LatestQueueCount objects, each representing
            the most recent queue count for a unique hospital.
        """
        return self.latest_queue_count_repo.get_all()