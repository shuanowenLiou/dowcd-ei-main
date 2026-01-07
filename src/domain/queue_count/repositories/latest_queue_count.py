from typing import Protocol
from src.db.models import LatestQueueCount


class ILatestQueueCountRepository(Protocol):
    """
    Latest queue count repository interface for dependency inversion.

    This repository is read-only as it queries from a database view.
    """

    def get_all(self) -> list[LatestQueueCount]:
        """
        Get all latest queue counts (one per hospital).

        Returns:
            List of LatestQueueCount objects, each representing
            the most recent queue count for a unique hospital.
        """
        ...
