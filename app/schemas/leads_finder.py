"""Pydantic schema for b2bsearch/b2b-leads-finder actor inputs."""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator

EmailType = Literal["any", "work", "personal"]
Seniority = Literal["cxo", "vp", "director", "manager", "founder", "other", "owner", "head", "partner", "senior", "entry", "other"]
CompanySize = Literal["1-10", "11-20", "21-50", "51-100", "101-200", "201-500", "501-1000", "1001-2000", "2001-5000", "5001-10000", "10001-20000", "20001-50000", "50000+"]

class LeadsFinderInput(BaseModel):
    """Validated UI filters mapped to the b2bsearch actor schema."""
    job_titles: Optional[List[str]] = Field(default=None, max_length=10)
    country: str = Field(default="IN", min_length=2, max_length=2, pattern=r"^[A-Za-z]{2}$")
    city: Optional[List[str]] = Field(default=None, max_length=10)
    industry: Optional[List[str]] = Field(default=None, max_length=20)
    email_type: EmailType = "any"
    size: Optional[List[CompanySize]] = None
    seniority_level: Optional[List[Seniority]] = Field(default=None, max_length=6)
    fetch_count: int = Field(default=100, ge=1, le=10000)

    @field_validator("country", mode="before")
    @classmethod
    def normalize_country(cls, value):
        return value.strip().upper() if isinstance(value, str) else value

    @field_validator("job_titles")
    @classmethod
    def validate_job_title_lengths(cls, value):
        if value is None:
            return value
        for title in value:
            if not 3 <= len(title.strip()) <= 64:
                raise ValueError("Each job title must be between 3 and 64 characters.")
        return [title.strip() for title in value]

    @field_validator("job_titles", "city", "industry", mode="before")
    @classmethod
    def normalize_text_lists(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            value = value.split(",")
        return [str(item).strip() for item in value if str(item).strip()]
