from typing import Protocol, Optional
from src.db.models import Hospital


class IHospitalRepository(Protocol):
    """
    Hospital repository interface for dependency inversion.

    This is a Protocol (structural subtyping), so any class implementing
    these methods can be used as a hospital repository.
    """

    def get_all(self) -> list[Hospital]:
        """
        Get all hospitals.

        Returns:
            List of all Hospital objects
        """
        ...

    def get_by_id(self, hospital_id: int) -> Optional[Hospital]:
        """
        Get hospital by ID.

        Args:
            hospital_id: Hospital ID

        Returns:
            Hospital object if found, None otherwise
        """
        ...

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
        ...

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
            Exception if hospital not found

        Note:
            This method does NOT commit. The caller is responsible for committing.
        """
        ...

    def delete(self, hospital_id: int) -> None:
        """
        Delete a hospital by ID.

        Args:
            hospital_id: Hospital ID

        Raises:
            Exception if hospital not found

        Note:
            This method does NOT commit. The caller is responsible for committing.
        """
        ...
