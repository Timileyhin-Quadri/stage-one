"""
Router: /api/profiles

Endpoints
---------
POST   /api/profiles         – create (with idempotency)
GET    /api/profiles          – list with optional filters
GET    /api/profiles/{id}     – fetch by id
DELETE /api/profiles/{id}     – delete by id
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from ..crud import (
    create_profile,
    delete_profile,
    get_profile_by_id,
    get_profile_by_name,
    list_profiles,
)
from ..database import get_db
from ..schemas import (
    ListProfileResponse,
    ProfileCreateRequest,
    ProfileFull,
    ProfileSummary,
    SingleProfileResponse,
)
from ..services import enrich_name

router = APIRouter(prefix="/api/profiles", tags=["profiles"])


# ---------------------------------------------------------------------------
# POST /api/profiles
# ---------------------------------------------------------------------------

@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=SingleProfileResponse,
)
async def create_profile_endpoint(
    body: ProfileCreateRequest,
    db: AsyncSession = Depends(get_db),
) -> SingleProfileResponse:
    name = body.name  # already stripped+lowercased by validator

    # --- Idempotency check ---
    existing = await get_profile_by_name(db, name)
    if existing:
        return SingleProfileResponse(
            status="success",
            message="Profile already exists",
            data=ProfileFull.model_validate(existing),
        )

    # --- Enrich via external APIs (may raise 502) ---
    enriched = await enrich_name(name)

    # --- Persist ---
    profile = await create_profile(db, name, enriched)

    return SingleProfileResponse(
        status="success",
        data=ProfileFull.model_validate(profile),
    )


# ---------------------------------------------------------------------------
# GET /api/profiles
# ---------------------------------------------------------------------------

@router.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=ListProfileResponse,
)
async def list_profiles_endpoint(
    gender:     Optional[str] = Query(default=None),
    country_id: Optional[str] = Query(default=None),
    age_group:  Optional[str] = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> ListProfileResponse:
    profiles = await list_profiles(db, gender=gender, country_id=country_id, age_group=age_group)

    return ListProfileResponse(
        status="success",
        count=len(profiles),
        data=[ProfileSummary.model_validate(p) for p in profiles],
    )


# ---------------------------------------------------------------------------
# GET /api/profiles/{id}
# ---------------------------------------------------------------------------

@router.get(
    "/{profile_id}",
    status_code=status.HTTP_200_OK,
    response_model=SingleProfileResponse,
)
async def get_profile_endpoint(
    profile_id: str,
    db: AsyncSession = Depends(get_db),
) -> SingleProfileResponse:
    profile = await get_profile_by_id(db, profile_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    return SingleProfileResponse(
        status="success",
        data=ProfileFull.model_validate(profile),
    )


# ---------------------------------------------------------------------------
# DELETE /api/profiles/{id}
# ---------------------------------------------------------------------------

@router.delete("/{profile_id}")
async def delete_profile_endpoint(
    profile_id: str,
    db: AsyncSession = Depends(get_db),
) -> Response:
    profile = await get_profile_by_id(db, profile_id)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    await delete_profile(db, profile)
    return Response(status_code=status.HTTP_204_NO_CONTENT)