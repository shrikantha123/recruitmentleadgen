"""Pydantic schemas for code_crafter/leads-finder actor inputs."""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


EmailStatus = Literal["validated", "not_validated", "unknown"]
CompanySize = Literal[
    "1-10", "11-20", "21-50", "51-100", "101-200", "201-500",
    "501-1000", "1001-2000", "2001-5000", "5001-10000",
    "10001-20000", "20001-50000", "50000+",
]
FundingStage = Literal[
    "seed", "angel", "series_a", "series_b", "series_c", "series_d",
    "series_e", "series_f", "venture_round", "debt_financing",
    "convertible_note", "private_equity_round", "other_round",
]
Seniority = Literal[
    "founder", "owner", "c_suite", "director", "partner", "vp",
    "head", "manager", "senior", "entry", "trainee",
]


class LeadsFinderInput(BaseModel):
    """Validated UI filters; mapped to the actor's exact input field names."""

    job_titles: Optional[List[str]] = Field(default=None, min_length=1)
    country: Optional[str] = None
    city: Optional[List[str]] = None
    industry: Optional[List[str]] = None
    email_status: Optional[List[EmailStatus]] = None
    size: Optional[List[CompanySize]] = None
    funding: Optional[List[FundingStage]] = None
    seniority_level: Optional[List[Seniority]] = None
    fetch_count: int = Field(default=100, ge=1, le=100000)
    file_name: str = Field(default="Leads", max_length=100)

    @field_validator("country", mode="before")
    @classmethod
    def normalize_country(cls, value):
        return value.strip().lower() if isinstance(value, str) and value.strip() else None

    @field_validator("job_titles", "city", "industry", mode="before")
    @classmethod
    def normalize_text_lists(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            value = value.split(",")
        return [str(item).strip() for item in value if str(item).strip()]
