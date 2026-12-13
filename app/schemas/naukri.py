"""
Pydantic schemas for Naukri Jobs Feed actor inputs.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class NaukriJobsInput(BaseModel):
    """Input schema for Naukri Jobs Feed actor with optimal filters."""

    keyword: str = Field(
        ...,
        description="Job search keyword (e.g., 'python developer', 'data analyst')"
    )
    location: Optional[str] = Field(
        default=None,
        description="Location filter (e.g., 'Bangalore', 'Mumbai', 'Delhi')"
    )
    maxResults: int = Field(
        default=50,
        description="Maximum number of jobs to return"
    )

    experience: Optional[str] = Field(
        default=None,
        description="Experience filter (e.g., '0-1', '3-6', '5+', 'senior')"
    )
    workMode: Optional[str] = Field(
        default=None,
        description="Work mode (office, remote, hybrid)"
    )
    datePosted: int = Field(
        default=7,
        description="Posted date filter in days (default: last 7 days)"
    )
    postedBy: str = Field(
        default="Company",
        description="Posting type (Company for direct employers, Consultant, Both)"
    )
    fetchDetails: bool = Field(
        default=True,
        description="Enable detail enrichment (descriptions, company metadata)"
    )
    compact: bool = Field(
        default=False,
        description="Return only core fields for faster processing"
    )
