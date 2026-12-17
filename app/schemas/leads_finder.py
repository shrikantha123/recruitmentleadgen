"""Pydantic schema for the Pipeline Labs Leads Finder actor inputs."""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field

JobTitle = Literal["CEO", "Human Resource", "HR", "Talent Acquisition Specialist", "VP"]
EmailStatus = Literal["verified", "unverified"]
IndianState = Literal[
    "Andaman and Nicobar Islands",
    "Andhra Pradesh",
    "Arunachal Pradesh",
    "Assam",
    "Bihar",
    "Chandigarh",
    "Chhattisgarh",
    "Dadra and Nagar Haveli and Daman and Diu",
    "Delhi",
    "Goa",
    "Gujarat",
    "Haryana",
    "Himachal Pradesh",
    "Jammu and Kashmir",
    "Jharkhand",
    "Karnataka",
    "Kerala",
    "Ladakh",
    "Lakshadweep",
    "Madhya Pradesh",
    "Maharashtra",
    "Manipur",
    "Meghalaya",
    "Mizoram",
    "Nagaland",
    "Odisha",
    "Puducherry",
    "Punjab",
    "Rajasthan",
    "Sikkim",
    "Tamil Nadu",
    "Telangana",
    "Tripura",
    "Uttar Pradesh",
    "Uttarakhand",
    "West Bengal",
]


class LeadsFinderInput(BaseModel):
    """Validated UI filters. Person country is always India."""

    job_titles: List[JobTitle] = Field(
        default_factory=lambda: [
            "CEO",
            "Human Resource",
            "HR",
            "Talent Acquisition Specialist",
            "VP",
        ],
        min_length=1,
    )
    email_status: EmailStatus = "verified"
    state: Optional[List[IndianState]] = None
    fetch_count: int = Field(default=100, ge=1, le=10000)
