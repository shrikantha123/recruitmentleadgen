"""
Pydantic schemas for the independent recruitment pipeline workflow.
"""

from typing import Any, Optional
from pydantic import BaseModel, Field

from app.schemas.leads_finder import LeadsFinderInput
from app.schemas.linkedin import LinkedInJobsInput
from app.schemas.mindcase import MindcaseFoundersInput, MindcaseFundingInput
from app.schemas.naukri import NaukriJobsInput


class WorkflowRunInput(BaseModel):
    """Input schema for running the recruitment pipeline."""

    linkedin: Optional[LinkedInJobsInput] = Field(
        default=None, description="LinkedIn job scraping parameters"
    )
    naukri: Optional[NaukriJobsInput] = Field(
        default=None, description="Naukri job scraping parameters"
    )
    mindcase_funding: Optional[MindcaseFundingInput] = Field(
        default=None, description="Mindcase funding companies parameters"
    )
    mindcase_founders: Optional[MindcaseFoundersInput] = Field(
        default=None, description="Mindcase founders parameters"
    )
    leads_finder: Optional[LeadsFinderInput] = Field(
        default=None, description="Independent B2B leads finder parameters"
    )


class PipelineRunResult(BaseModel):
    """Result schema for a completed or retrieved pipeline run."""

    run_id: int
    status: str
    stages: list[dict[str, Any]] = Field(default_factory=list)
    counts: dict[str, int] = Field(default_factory=dict)
    leads: list[dict[str, Any]] = Field(default_factory=list)
    linkedin_jobs: list[dict[str, Any]] = Field(default_factory=list)
    naukri_jobs: list[dict[str, Any]] = Field(default_factory=list)
    mindcase_companies: list[dict[str, Any]] = Field(default_factory=list)
    mindcase_founders: list[dict[str, Any]] = Field(default_factory=list)
    combined_companies: list[dict[str, Any]] = Field(default_factory=list)
