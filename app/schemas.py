"""
Pydantic schemas for request bodies and response payloads.
Separating schemas from ORM models keeps the API contract explicit and testable.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, field_validator


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------

class ProfileCreateRequest(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("name must not be empty")
        return v.strip().lower()


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------

class ProfileFull(BaseModel):
    """Full profile returned by POST and GET /api/profiles/{id}."""
    id: str
    name: str
    gender: Optional[str]
    gender_probability: Optional[float]
    sample_size: Optional[int]
    age: Optional[int]
    age_group: Optional[str]
    country_id: Optional[str]
    country_probability: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}


class ProfileSummary(BaseModel):
    """Slim profile returned by GET /api/profiles list endpoint."""
    id: str
    name: str
    gender: Optional[str]
    age: Optional[int]
    age_group: Optional[str]
    country_id: Optional[str]

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Envelope wrappers
# ---------------------------------------------------------------------------

class SingleProfileResponse(BaseModel):
    status: str = "success"
    message: Optional[str] = None
    data: ProfileFull


class ListProfileResponse(BaseModel):
    status: str = "success"
    count: int
    data: List[ProfileSummary]


class ErrorResponse(BaseModel):
    status: str = "error"
    message: str