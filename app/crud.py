"""
CRUD layer – all database read/write operations.
Route handlers call these functions; they never touch SQLAlchemy directly.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Profile
from .services import EnrichedProfile
from .utils import classify_age_group, generate_uuid7


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------

async def create_profile(
    db: AsyncSession,
    name: str,
    enriched: EnrichedProfile,
) -> Profile:
    profile = Profile(
        id=generate_uuid7(),
        name=name,
        gender=enriched.gender,
        gender_probability=enriched.gender_probability,
        sample_size=enriched.sample_size,
        age=enriched.age,
        age_group=classify_age_group(enriched.age),
        country_id=enriched.country_id,
        country_probability=enriched.country_probability,
        created_at=datetime.now(timezone.utc),
    )
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return profile


# ---------------------------------------------------------------------------
# Read
# ---------------------------------------------------------------------------

async def get_profile_by_id(db: AsyncSession, profile_id: str) -> Optional[Profile]:
    result = await db.execute(select(Profile).where(Profile.id == profile_id))
    return result.scalar_one_or_none()


async def get_profile_by_name(db: AsyncSession, name: str) -> Optional[Profile]:
    result = await db.execute(
        select(Profile).where(Profile.name == name.strip().lower())
    )
    return result.scalar_one_or_none()


async def list_profiles(
    db: AsyncSession,
    gender: Optional[str] = None,
    country_id: Optional[str] = None,
    age_group: Optional[str] = None,
) -> List[Profile]:
    query = select(Profile)

    if gender:
        query = query.where(Profile.gender == gender.lower())
    if country_id:
        query = query.where(Profile.country_id == country_id.upper())
    if age_group:
        query = query.where(Profile.age_group == age_group.lower())

    result = await db.execute(query)
    return list(result.scalars().all())


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------

async def delete_profile(db: AsyncSession, profile: Profile) -> None:
    await db.delete(profile)
    await db.commit()