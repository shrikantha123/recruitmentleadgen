"""
Naukri job SQLAlchemy model.
"""

from typing import Any, Optional

from sqlalchemy import Boolean, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class NaukriJob(Base):
    """Stores scraped Naukri job postings."""

    __tablename__ = "naukri_jobs"
    __table_args__ = (
        UniqueConstraint("pipeline_run_id", "job_id", name="uq_naukri_run_job"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pipeline_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("pipeline_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    job_id: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    job_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company_website: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    company_domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    experience: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    salary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    posted_date: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    posted_at: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    is_consultant: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    naukri_company_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    skills: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    raw: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
