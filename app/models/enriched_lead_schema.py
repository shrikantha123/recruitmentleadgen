"""
Enriched lead SQLAlchemy model.
"""

from datetime import datetime, timezone
from typing import Any, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class EnrichedLead(Base):
    """Stores B2B leads from olympus/b2b-leads-finder."""

    __tablename__ = "enriched_leads"
    __table_args__ = (
        UniqueConstraint("company_id", "lead_key", name="uq_company_lead"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pipeline_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("pipeline_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    lead_key: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    job_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company_domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("companies.id"), nullable=True
    )
    source_company_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    email_status: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    linkedin_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    state: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    employee_size: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    company_total_funding: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    seniority_level: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    functional_level: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    personal_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    source: Mapped[str] = mapped_column(
        String(64), default="leads_finder", nullable=False
    )
    founder_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("mindcase_founders.id"), nullable=True
    )
    score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    qualified: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    reject_reason: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    contacted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    raw: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
