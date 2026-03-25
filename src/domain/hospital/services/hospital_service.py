"""
Hospital business logic service.

This service encapsulates all hospital-related business operations including
CRUD operations for hospitals.
"""

from typing import Optional
from src.db.models import Hospital
from src.domain.hospital.repositories.hospital import IHospitalRepository
from src.domain.hospital.exceptions import HospitalNotFound


class HospitalService:
    """
    Hospital domain service.

    Handles hospital-related business logic including creation, retrieval,
    update, and deletion of hospitals.
    """

    def __init__(self, hospital_repo: IHospitalRepository):
        """
        Initialize HospitalService with dependencies.

        Args:
            hospital_repo: Hospital repository implementation
        """
        self.hospital_repo = hospital_repo

    def get_all_hospitals(self) -> list[Hospital]:
        """
        Get all hospitals.

        Returns:
            List of all Hospital objects
        """
        return self.hospital_repo.get_all()

    def get_hospital_by_id(self, hospital_id: int) -> Hospital:
        """
        Get hospital by ID.

        Args:
            hospital_id: Hospital ID

        Returns:
            Hospital object

        Raises:
            HospitalNotFound: If hospital does not exist
        """
        hospital = self.hospital_repo.get_by_id(hospital_id)
        if not hospital:
            raise HospitalNotFound(f"Hospital {hospital_id} not found")
        return hospital

    def create_hospital(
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
            Created Hospital object
        """
        return self.hospital_repo.create(
            name=name,
            address=address,
            phone=phone,
            email=email,
            avg_completion_days=avg_completion_days
        )

    def update_hospital(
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
            HospitalNotFound: If hospital does not exist
        """
        try:
            return self.hospital_repo.update(
                hospital_id=hospital_id,
                name=name,
                address=address,
                phone=phone,
                email=email,
                avg_completion_days=avg_completion_days
            )
        except ValueError as e:
            # Convert repository ValueError to domain exception
            raise HospitalNotFound(str(e))

    def delete_hospital(self, hospital_id: int) -> None:
        """
        Delete a hospital by ID.

        Args:
            hospital_id: Hospital ID

        Raises:
            HospitalNotFound: If hospital does not exist
        """
        try:
            self.hospital_repo.delete(hospital_id)
        except ValueError as e:
            # Convert repository ValueError to domain exception
            raise HospitalNotFound(str(e))
