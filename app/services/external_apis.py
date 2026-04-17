"""
External API integration layer.

All three APIs are called *concurrently* with asyncio.gather for low latency.
Raises HTTPException(502) with a descriptive message if any API returns
invalid / missing data as specified in the task brief.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Optional

import httpx
from fastapi import HTTPException


# ---------------------------------------------------------------------------
# Typed containers for raw API responses
# ---------------------------------------------------------------------------

@dataclass
class GenderizeResult:
    gender: Optional[str]
    gender_probability: Optional[float]
    sample_size: Optional[int]


@dataclass
class AgifyResult:
    age: Optional[int]


@dataclass
class NationalizeResult:
    country_id: Optional[str]
    country_probability: Optional[float]


@dataclass
class EnrichedProfile:
    """Aggregated result from all three APIs, ready to be persisted."""
    gender: str
    gender_probability: float
    sample_size: int
    age: int
    country_id: str
    country_probability: float


# ---------------------------------------------------------------------------
# Individual API callers
# ---------------------------------------------------------------------------

async def _fetch_genderize(client: httpx.AsyncClient, name: str) -> GenderizeResult:
    try:
        resp = await client.get("https://api.genderize.io", params={"name": name})
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        raise HTTPException(502, detail="Genderize returned an invalid response")

    gender = data.get("gender")
    count  = data.get("count", 0)

    if not gender or not count:
        raise HTTPException(
            status_code=502,
            detail="Genderize returned an invalid response",
        )

    return GenderizeResult(
        gender=gender,
        gender_probability=data.get("probability"),
        sample_size=count,
    )


async def _fetch_agify(client: httpx.AsyncClient, name: str) -> AgifyResult:
    try:
        resp = await client.get("https://api.agify.io", params={"name": name})
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        raise HTTPException(502, detail="Agify returned an invalid response")

    age = data.get("age")
    if age is None:
        raise HTTPException(
            status_code=502,
            detail="Agify returned an invalid response",
        )

    return AgifyResult(age=age)


async def _fetch_nationalize(client: httpx.AsyncClient, name: str) -> NationalizeResult:
    try:
        resp = await client.get("https://api.nationalize.io", params={"name": name})
        resp.raise_for_status()
        data = resp.json()
    except Exception:
        raise HTTPException(502, detail="Nationalize returned an invalid response")

    countries: list = data.get("country", [])
    if not countries:
        raise HTTPException(
            status_code=502,
            detail="Nationalize returned an invalid response",
        )

    # Pick country with highest probability
    top = max(countries, key=lambda c: c.get("probability", 0))
    return NationalizeResult(
        country_id=top.get("country_id"),
        country_probability=top.get("probability"),
    )


# ---------------------------------------------------------------------------
# Public façade – called by the route handler
# ---------------------------------------------------------------------------

async def enrich_name(name: str) -> EnrichedProfile:
    """
    Call all three external APIs concurrently and return an aggregated result.
    Any API failure surfaces as an HTTPException(502).
    """
    async with httpx.AsyncClient(timeout=10.0) as client:
        gender_task     = _fetch_genderize(client, name)
        age_task        = _fetch_agify(client, name)
        nationalize_task = _fetch_nationalize(client, name)

        # gather propagates the first exception immediately
        gender_result, age_result, nation_result = await asyncio.gather(
            gender_task, age_task, nationalize_task
        )

    return EnrichedProfile(
        gender=gender_result.gender,
        gender_probability=gender_result.gender_probability,
        sample_size=gender_result.sample_size,
        age=age_result.age,
        country_id=nation_result.country_id,
        country_probability=nation_result.country_probability,
    )