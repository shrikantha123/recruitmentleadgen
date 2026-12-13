"""
LinkedIn job SQLAlchemy model.
"""

from typing import Any, Optional

from sqlalchemy import Boolean, ForeignKey, Integer, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class LinkedinJob(Base):
    """Stores scraped LinkedIn job postings."""

    __tablename__ = "linkedin_jobs"
    __table_args__ = (
        UniqueConstraint("pipeline_run_id", "job_id", name="uq_linkedin_run_job"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pipeline_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("pipeline_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    job_id: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    job_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    company_website: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    company_domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    posted_date: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    is_actively_hiring: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    salary_range: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    num_applicants: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    poster_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    poster_profile_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    contact_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    raw: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
