from fastapi import APIRouter, Depends, status
from src.api.schemas.hospital import (
    HospitalCreateRequest,
    HospitalUpdateRequest,
    HospitalResponse,
)
from src.application.dependencies import (
    require_permission,
    get_hospital_service,
)
from src.domain.hospital.services import HospitalService

router = APIRouter(prefix="/api/hospitals", tags=["Hospitals"])


@router.get("", response_model=list[HospitalResponse])
async def list_hospitals(
    _: int = Depends(require_permission("read", "hospital")),
    hospital_service: HospitalService = Depends(get_hospital_service)
):
    """
    List all hospitals.

    Requires: read:hospital permission (admin, case_manager, gov_staff)
    """
    hospitals = hospital_service.get_all_hospitals()
    return hospitals


@router.get("/{hospital_id}", response_model=HospitalResponse)
async def get_hospital(
    hospital_id: int,
    _: int = Depends(require_permission("read", "hospital")),
    hospital_service: HospitalService = Depends(get_hospital_service)
):
    """
    Get a hospital by ID.

    Requires: read:hospital permission (admin, case_manager, gov_staff)
    """
    hospital = hospital_service.get_hospital_by_id(hospital_id)
    return hospital


@router.post("", response_model=HospitalResponse, status_code=status.HTTP_201_CREATED)
async def create_hospital(
    hospital_data: HospitalCreateRequest,
    _: int = Depends(require_permission("create", "hospital")),
    hospital_service: HospitalService = Depends(get_hospital_service)
):
    """
    Create a new hospital.

    Requires: create:hospital permission (admin only)
    """
    hospital = hospital_service.create_hospital(
        name=hospital_data.name,
        address=hospital_data.address,
        phone=hospital_data.phone,
        email=hospital_data.email,
        avg_completion_days=hospital_data.avg_completion_days
    )
    return hospital


@router.put("/{hospital_id}", response_model=HospitalResponse)
async def update_hospital(
    hospital_id: int,
    hospital_data: HospitalUpdateRequest,
    _: int = Depends(require_permission("update", "hospital")),
    hospital_service: HospitalService = Depends(get_hospital_service)
):
    """
    Update an existing hospital.

    Requires: update:hospital permission (admin only)
    """
    hospital = hospital_service.update_hospital(
        hospital_id=hospital_id,
        name=hospital_data.name,
        address=hospital_data.address,
        phone=hospital_data.phone,
        email=hospital_data.email,
        avg_completion_days=hospital_data.avg_completion_days
    )
    return hospital


@router.delete("/{hospital_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_hospital(
    hospital_id: int,
    _: int = Depends(require_permission("delete", "hospital")),
    hospital_service: HospitalService = Depends(get_hospital_service)
):
    """
    Delete a hospital by ID.

    Requires: delete:hospital permission (admin only)
    """
    hospital_service.delete_hospital(hospital_id)
    return None