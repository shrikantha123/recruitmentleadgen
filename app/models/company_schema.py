"""Company SQLAlchemy model shared by scraped jobs and leads."""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Company(Base):
    """Canonical company records used by the existing PostgreSQL schema."""

    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    domain: Mapped[Optional[str]] = mapped_column(String(255), unique=True, nullable=True)
    linkedin_url: Mapped[Optional[str]] = mapped_column(Text, unique=True, nullable=True)
    job_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    company_status: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    total_raised_usd: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    last_round_stage: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    is_consultant: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    enrichment_status: Mapped[str] = mapped_column(
        String(64), default="pending", nullable=False
    )
    enriched_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
