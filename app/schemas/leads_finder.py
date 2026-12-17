"""Pydantic schema for the pipelinelabs Leads Finder actor inputs."""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

JobTitle = Literal["CEO", "Human Resource", "HR", "Talent Acquisition Specialist", "VP"]
EmailStatus = Literal["verified", "unverified"]
IndianState = Literal["Andhra Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu And Kashmir", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"]


class LeadsFinderInput(BaseModel):
    """Validated UI filters. The person country is always India."""
    job_titles: List[JobTitle] = Field(default_factory=lambda: ["CEO", "Human Resource", "HR", "Talent Acquisition Specialist", "VP"], min_length=1)
    email_status: EmailStatus = "verified"
    state: Optional[List[IndianState]] = None
    fetch_count: int = Field(default=100, ge=1, le=10000)
