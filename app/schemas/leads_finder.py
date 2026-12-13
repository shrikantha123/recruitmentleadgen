"""
Pydantic schemas for Leads Finder actor inputs (olympus/b2b-leads-finder).
"""

from typing import List, Optional, Union
from pydantic import BaseModel, Field, field_validator


class LeadsFinderInput(BaseModel):
    """Input schema for olympus/b2b-leads-finder actor."""

    role: Optional[List[str]] = Field(
        default=None,
        description="Job titles / roles of the person"
    )
    country: Optional[List[str]] = Field(
        default=None,
        description="Country of the person"
    )
    state: Optional[List[str]] = Field(
        default=None,
        description="State of the person"
    )
    employee_size: Optional[Union[List[str], str]] = Field(
        default=None,
        description="Company employee size"
    )

    @field_validator("employee_size", mode="before")
    @classmethod
    def normalize_employee_size(cls, v):
        alias = {
            "1-10": "1 - 10",
            "11-50": "11 - 50",
            "51-200": "51 - 200",
            "201-500": "201 - 500",
            "501-1000": "501 - 1000",
            "1001-5000": "1001 - 5000",
            "5001-10000": "5001 - 10000",
        }
        if isinstance(v, str):
            v = v.strip()
            return [alias.get(v, v)] if v else None
        if isinstance(v, list):
            return [alias.get(str(x).strip(), str(x).strip()) for x in v if str(x).strip()]
        return v
    industry: Optional[List[str]] = Field(
        default=None,
        description="Company industry"
    )
    max_results: int = Field(
        default=100,
        ge=1,
        description="Maximum leads to fetch"
    )
