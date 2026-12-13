"""
Mindcase founder SQLAlchemy model.
"""

from typing import Any, Optional

from sqlalchemy import Boolean, ForeignKey, Integer, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class MindcaseFounder(Base):
    """Stores founder details scraped from Mindcase."""

    __tablename__ = "mindcase_founders"
    __table_args__ = (
        UniqueConstraint("mindcase_company_pk", "full_name", name="uq_mindcase_founder_pk_name"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pipeline_run_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("pipeline_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    mindcase_company_id: Mapped[str] = mapped_column(String(128), nullable=False)
    mindcase_company_pk: Mapped[int] = mapped_column(
        Integer, ForeignKey("mindcase_companies.id"), nullable=False
    )
    name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    role: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    now_title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    now_company: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    linkedin_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    still_at_company: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    raw: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
