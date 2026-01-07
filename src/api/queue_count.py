"""
Queue count API endpoints.

This module contains API endpoints for managing queue counts within hospitals.
All endpoints are nested under /api/hospitals/{hospital_id}/queue-counts.
"""

from fastapi import APIRouter, Depends, Path
from src.api.schemas.queue_count import (
    QueueCountCreateRequest,
    QueueCountUpdateRequest,
    QueueCountResponse,
)
from src.application.dependencies import (
    get_queue_count_service,
    get_permission_service,
    require_permission,
    get_current_user,
)
from src.domain.queue_count.services import QueueCountService
from src.domain.auth.services import PermissionService
from src.domain.auth.exceptions import PermissionDenied
from src.db.models import User
from fastapi import HTTPException

router = APIRouter(prefix="/api", tags=["Queue Counts"])


@router.get(
    "/hospitals/{hospital_id}/queue-counts",
    response_model=list[QueueCountResponse]
)
async def list_queue_counts(
    hospital_id: int = Path(..., description="Hospital ID"),
    service: QueueCountService = Depends(get_queue_count_service),
    user_id: int = Depends(require_permission("read", "queue_count"))
):
    """
    Get all queue counts for a specific hospital.

    Returns all queue count records for the specified hospital,
    ordered by updated_at descending.

    Requires: read:queue_count permission (admin, case_manager, gov_staff)
    """
    queue_counts = service.get_by_hospital_id(hospital_id)
    return queue_counts


@router.get(
    "/hospitals/{hospital_id}/queue-counts/{queue_count_id}",
    response_model=QueueCountResponse
)
async def get_queue_count(
    hospital_id: int = Path(..., description="Hospital ID"),
    queue_count_id: int = Path(..., description="Queue count ID"),
    service: QueueCountService = Depends(get_queue_count_service),
    user_id: int = Depends(require_permission("read", "queue_count"))
):
    """
    Get a specific queue count by ID.

    Returns a single queue count record.

    Requires: read:queue_count permission (admin, case_manager, gov_staff)
    """
    queue_count = service.get_by_id(queue_count_id)
    return queue_count


@router.post(
    "/hospitals/{hospital_id}/queue-counts",
    response_model=QueueCountResponse,
    status_code=201
)
async def create_queue_count(
    hospital_id: int = Path(..., description="Hospital ID"),
    request: QueueCountCreateRequest = ...,
    service: QueueCountService = Depends(get_queue_count_service),
    user: User = Depends(get_current_user),
    permission_service: PermissionService = Depends(get_permission_service)
):
    """
    Create a new queue count record for a hospital.

    Creates a new queue count record with the specified count value.

    Requires: create:queue_count permission (admin, case_manager)
    Object-level: case_manager can only create for their own hospital
    """
    try:
        # Layer 1: RBAC permission check
        permission_service.require_permission(user.id, "create", "queue_count")

        # Layer 2: Object-level check for case_manager
        if user.user_roles and user.user_roles[0].role.name == "case_manager":
            if user.hospital_id != hospital_id:
                raise PermissionDenied(
                    f"case_manager can only create queue counts for their own hospital (hospital_id={user.hospital_id})"
                )
    except PermissionDenied as e:
        raise HTTPException(status_code=403, detail=str(e))

    queue_count = service.create(
        hospital_id=hospital_id,
        user_id=user.id,
        count=request.count
    )
    return queue_count


@router.put(
    "/hospitals/{hospital_id}/queue-counts/{queue_count_id}",
    response_model=QueueCountResponse
)
async def update_queue_count(
    hospital_id: int = Path(..., description="Hospital ID"),
    queue_count_id: int = Path(..., description="Queue count ID"),
    request: QueueCountUpdateRequest = ...,
    service: QueueCountService = Depends(get_queue_count_service),
    user: User = Depends(get_current_user),
    permission_service: PermissionService = Depends(get_permission_service)
):
    """
    Update an existing queue count record.

    Updates the count value of an existing queue count record.

    Requires: update:queue_count permission (admin, case_manager)
    Object-level: case_manager can only update queue counts for their own hospital
    """
    try:
        # Layer 1: RBAC permission check
        permission_service.require_permission(user.id, "update", "queue_count")

        # Layer 2: Object-level check for case_manager
        if user.user_roles and user.user_roles[0].role.name == "case_manager":
            from src.domain.queue_count.exceptions import QueueCountNotFound
            try:
                queue_count = service.get_by_id(queue_count_id)
                if queue_count.hospital_id != user.hospital_id:
                    raise PermissionDenied(
                        f"case_manager can only update queue counts for their own hospital (hospital_id={user.hospital_id})"
                    )
            except QueueCountNotFound:
                raise HTTPException(status_code=404, detail=f"Queue count with id {queue_count_id} not found")
    except PermissionDenied as e:
        raise HTTPException(status_code=403, detail=str(e))

    queue_count = service.update(
        queue_count_id=queue_count_id,
        count=request.count
    )
    return queue_count


@router.delete(
    "/hospitals/{hospital_id}/queue-counts/{queue_count_id}",
    status_code=204
)
async def delete_queue_count(
    hospital_id: int = Path(..., description="Hospital ID"),
    queue_count_id: int = Path(..., description="Queue count ID"),
    service: QueueCountService = Depends(get_queue_count_service),
    user_id: int = Depends(require_permission("delete", "queue_count"))
):
    """
    Delete a queue count record.

    Deletes an existing queue count record.

    Requires: delete:queue_count permission (admin only)
    Note: case_manager CANNOT delete queue counts
    """
    service.delete(queue_count_id)
    return None
