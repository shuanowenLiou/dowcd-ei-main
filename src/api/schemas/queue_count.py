"""
Queue count API schemas.

This module contains Pydantic models for queue count-related API requests and responses.
"""

from datetime import datetime
from pydantic import BaseModel, Field
from src.api.schemas.hospital import HospitalResponse


class QueueCountCreateRequest(BaseModel):
    """Request schema for creating a new queue count."""

    count: int = Field(..., ge=0, description="Queue count value (must be >= 0)")


class QueueCountUpdateRequest(BaseModel):
    """Request schema for updating a queue count."""

    count: int = Field(..., ge=0, description="Queue count value (must be >= 0)")


class QueueCountResponse(BaseModel):
    """Response schema for queue count."""

    id: int
    hospital_id: int
    user_id: int
    count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LatestQueueCountResponse(BaseModel):
    """Response schema for latest queue count with full hospital information."""

    id: int
    hospital_id: int
    user_id: int
    count: int
    created_at: datetime
    updated_at: datetime
    hospital: HospitalResponse

    class Config:
        from_attributes = True
