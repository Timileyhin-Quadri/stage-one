"""
Database setup: SQLAlchemy async engine + session factory.
Uses SQLite via aiosqlite for zero-config local persistence.
Swap DATABASE_URL to PostgreSQL / MySQL without touching any other module.
"""

import os

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./profiles.db",
)

engine = create_async_engine(
    DATABASE_URL,
    echo=False,          # set True to log SQL statements during development
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""


# ---------------------------------------------------------------------------
# Dependency – used by FastAPI route handlers via Depends()
# ---------------------------------------------------------------------------

async def get_db() -> AsyncSession:  # type: ignore[return]
    async with AsyncSessionLocal() as session:
        yield session