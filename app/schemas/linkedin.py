"""
Pydantic schemas for LinkedIn Job Scraper actor inputs.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class LinkedInJobsInput(BaseModel):
    """Input schema for LinkedIn Job Scraper actor with optimal filters."""

    jobs_titles: List[str] = Field(
        ...,
        description="List of job titles or keywords to search"
    )
    location: Optional[str] = Field(
        default="India",
        description="Broad location (e.g., 'India', 'United States')"
    )
    cities: Optional[List[str]] = Field(
        default=None,
        description="Specific cities to search"
    )
    company_names: Optional[List[str]] = Field(
        default=None,
        description="Only jobs from these companies"
    )
    posted_within: str = Field(
        default="Past Week",
        description="Posting time (Any Time, Past 24 hours, Past Week, Past Month)"
    )
    easy_apply: bool = Field(
        default=False,
        description="Only jobs with Easy Apply"
    )
    include_job_details: bool = Field(
        default=True,
        description="Include full job details (description, salary, etc.)"
    )
    include_full_company_details: bool = Field(
        default=True,
        description="Include company details (followers, industry, website)"
    )
    scrape_mode: str = Field(
        default="detailed",
        description="Scrape mode (quick, detailed, full)"
    )
    jobs_entries: int = Field(
        default=50,
        ge=10,
        description="Maximum number of job entries to return (minimum 10)"
    )
