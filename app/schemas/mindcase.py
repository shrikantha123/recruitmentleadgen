"""
Pydantic schemas for Mindcase API inputs.
"""

from typing import List, Optional
from pydantic import AliasChoices, BaseModel, Field, field_validator

FUNDING_ROUND_STAGES = (
    "Angel",
    "Pre-Seed",
    "Seed",
    "Pre-Series A",
    "Series A",
    "Pre-Series B",
    "Series B",
    "Series C",
    "Series D",
    "Series E",
    "Series F",
    "Undisclosed",
)


class MindcaseFundingInput(BaseModel):
    """Input schema for Mindcase Funding Companies API."""

    companyIds: Optional[List[str]] = Field(
        default=None,
        description="Specific company IDs to fetch"
    )
    nameOrWebsite: Optional[str] = Field(
        default=None,
        description="Company name or website to search for"
    )
    status: str = Field(
        default="live",
        description="Company status (live, acquired, shut_down, listed)"
    )
    sector: Optional[str] = Field(
        default=None,
        description="Industry sector filter"
    )
    hqCountry: Optional[str] = Field(
        default="India",
        description="Headquarters country filter"
    )
    investor: Optional[str] = Field(
        default=None,
        description="Investor name to filter by"
    )
    minTotalRaised: Optional[int] = Field(
        default=100000,
        validation_alias=AliasChoices(
            "minTotalRaised", "minTotalRaisedUsd"
        ),
        description="Minimum total raised in USD (default: $1M)"
    )
    lastRoundFrom: Optional[str] = Field(
        default=None,
        description="Last round stage filter (e.g., 'Series A')"
    )
    lastRoundTo: Optional[str] = Field(
        default=None,
        description="Last round stage filter upper bound"
    )
    startDate: Optional[str] = Field(
        default=None,
        description="Start date filter (YYYY-MM-DD)"
    )
    endDate: Optional[str] = Field(
        default=None,
        description="End date filter (YYYY-MM-DD)"
    )
    maxResults: Optional[int] = Field(
        default=100,
        description="Maximum number of results to return"
    )


class MindcaseFoundersInput(BaseModel):
    """Input schema for Mindcase Funding Founders API."""

    companyIds: Optional[List[str]] = Field(
        default=None,
        description="Specific company IDs to fetch founders for"
    )
    founderName: Optional[str] = Field(
        default=None,
        description="Founder name to search for"
    )
    stillAtCompany: Optional[str] = Field(
        default="yes",
        description="Filter by whether still at company (yes or no)"
    )
    nowCompany: Optional[str] = Field(
        default=None,
        description="Current company name to filter by"
    )
    maxResults: Optional[int] = Field(
        default=50,
        description="Maximum number of results to return"
    )

    @field_validator("stillAtCompany", mode="before")
    @classmethod
    def normalize_still_at_company(cls, value):
        """Normalize legacy boolean-style values to the Mindcase API format."""
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"true", "yes"}:
                return "yes"
            if normalized in {"false", "no"}:
                return "no"
            if normalized in {"", "all"}:
                return None
        return value
