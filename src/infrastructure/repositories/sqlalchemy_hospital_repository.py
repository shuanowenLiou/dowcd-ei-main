from typing import Optional
from sqlalchemy.orm import Session
from src.db.models import Hospital


class SQLAlchemyHospitalRepository:
    """
    Hospital repository implementation using SQLAlchemy.

    This class implements the IHospitalRepository protocol defined in the domain layer.
    It encapsulates all SQLAlchemy-specific query logic for Hospital entities.
    """

    def __init__(self, db: Session):
        """
        Initialize repository with database session.

        Args:
            db: SQLAlchemy Session instance
        """
        self.db = db

    def get_all(self) -> list[Hospital]:
        """
        Get all hospitals.

        Returns:
            List of all Hospital objects
        """
        return self.db.query(Hospital).all()

    def get_by_id(self, hospital_id: int) -> Optional[Hospital]:
        """
        Get hospital by ID.

        Args:
            hospital_id: Hospital ID

        Returns:
            Hospital object if found, None otherwise
        """
        return self.db.query(Hospital).filter(Hospital.id == hospital_id).first()

    def create(
        self,
        name: str,
        address: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        avg_completion_days: Optional[int] = None
    ) -> Hospital:
        """
        Create a new hospital.

        Args:
            name: Hospital name (required)
            address: Hospital address (optional)
            phone: Hospital phone number (optional)
            email: Hospital email (optional)
            avg_completion_days: Average completion days (optional)

        Returns:
            Created Hospital object with generated ID

        Note:
            This method flushes the session to get the hospital ID but does NOT commit.
            The caller is responsible for committing the transaction.
        """
        hospital = Hospital(
            name=name,
            address=address,
            phone=phone,
            email=email,
            avg_completion_days=avg_completion_days
        )
        self.db.add(hospital)
        self.db.flush()  # Get hospital.id without committing
        return hospital

    def update(
        self,
        hospital_id: int,
        name: str,
        address: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
        avg_completion_days: Optional[int] = None
    ) -> Hospital:
        """
        Update an existing hospital.

        Args:
            hospital_id: Hospital ID
            name: Hospital name (required)
            address: Hospital address (optional)
            phone: Hospital phone number (optional)
            email: Hospital email (optional)
            avg_completion_days: Average completion days (optional)

        Returns:
            Updated Hospital object

        Raises:
            ValueError: If hospital not found

        Note:
            This method does NOT commit. The caller is responsible for committing.
        """
        hospital = self.get_by_id(hospital_id)
        if not hospital:
            raise ValueError(f"Hospital with ID {hospital_id} not found")

        hospital.name = name
        hospital.address = address
        hospital.phone = phone
        hospital.email = email
        hospital.avg_completion_days = avg_completion_days

        self.db.flush()
        return hospital

    def delete(self, hospital_id: int) -> None:
        """
        Delete a hospital by ID.

        Args:
            hospital_id: Hospital ID

        Raises:
            ValueError: If hospital not found

        Note:
            This method does NOT commit. The caller is responsible for committing.
        """
        hospital = self.get_by_id(hospital_id)
        if not hospital:
            raise ValueError(f"Hospital with ID {hospital_id} not found")

        self.db.delete(hospital)
        self.db.flush()