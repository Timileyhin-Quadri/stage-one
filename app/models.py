"""
ORM model for the `profiles` table.
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Profile(Base):
    __tablename__ = "profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)

    # Identity
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)

    # Genderize data
    gender: Mapped[str | None]         = mapped_column(String(20),  nullable=True)
    gender_probability: Mapped[float | None] = mapped_column(Float, nullable=True)
    sample_size: Mapped[int | None]    = mapped_column(Integer,      nullable=True)

    # Agify data
    age: Mapped[int | None]            = mapped_column(Integer,      nullable=True)
    age_group: Mapped[str | None]      = mapped_column(String(20),   nullable=True)

    # Nationalize data
    country_id: Mapped[str | None]     = mapped_column(String(10),   nullable=True)
    country_probability: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )