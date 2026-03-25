"""
Hospital API schemas.

This module contains Pydantic models for hospital-related API requests
and responses. These schemas define the structure and validation rules for
data flowing through the hospital endpoints.

Schemas:
    HospitalCreateRequest: Create hospital request model
    HospitalUpdateRequest: Update hospital request model
    HospitalResponse: Hospital information response model
"""

from datetime import datetime
from pydantic import BaseModel, Field


# Create Hospital
class HospitalCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    address: str | None = Field(None, max_length=255)
    phone: str | None = Field(None, max_length=255)
    email: str | None = Field(None, max_length=255)
    avg_completion_days: int | None = Field(None, ge=0)


# Update Hospital
class HospitalUpdateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    address: str | None = Field(None, max_length=255)
    phone: str | None = Field(None, max_length=255)
    email: str | None = Field(None, max_length=255)
    avg_completion_days: int | None = Field(None, ge=0)


# Hospital Response
class HospitalResponse(BaseModel):
    id: int
    name: str
    address: str | None
    phone: str | None
    email: str | None
    avg_completion_days: int | None
    reservation_url: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
