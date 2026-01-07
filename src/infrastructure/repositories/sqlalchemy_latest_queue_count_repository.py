from sqlalchemy.orm import Session
from src.db.models import LatestQueueCount


class SQLAlchemyLatestQueueCountRepository:
    """
    Latest queue count repository implementation using SQLAlchemy.

    This class implements the ILatestQueueCountRepository protocol.
    It queries from the latest_queue_counts database view.
    """

    def __init__(self, db: Session):
        """
        Initialize repository with database session.

        Args:
            db: SQLAlchemy Session instance
        """
        self.db = db

    def get_all(self) -> list[LatestQueueCount]:
        """
        Get all latest queue counts (one per hospital).

        Returns:
            List of LatestQueueCount objects, each representing
            the most recent queue count for a unique hospital.
        """
        return self.db.query(LatestQueueCount).all()