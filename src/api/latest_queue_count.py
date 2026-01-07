from fastapi import APIRouter, Depends
from src.api.schemas.queue_count import LatestQueueCountResponse
from src.application.dependencies import get_latest_queue_count_service
from src.domain.queue_count.services import LatestQueueCountService

router = APIRouter(prefix="/api/latest-queue-counts", tags=["Queue Counts"])


@router.get("", response_model=list[LatestQueueCountResponse])
async def list_latest_queue_counts(
    service: LatestQueueCountService = Depends(get_latest_queue_count_service)
):
    """
    Get the latest queue count for each hospital.

    Returns one queue count record per hospital, representing the most
    recent count based on updated_at timestamp.

    Requires: read:queue_count permission (admin, case_manager, gov_staff)
    """
    latest_counts = service.get_all_latest_queue_counts()
    return latest_counts