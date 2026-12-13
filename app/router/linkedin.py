"""
Router for LinkedIn endpoint.
"""

from typing import List

from fastapi import APIRouter, Depends

from app.dependencies import get_linkedin_source
from app.schemas.linkedin import LinkedInJobsInput
from app.sources.linkedin import LinkedInSource

router = APIRouter(prefix="/linkedin", tags=["LinkedIn"])


@router.post("/scrape-jobs", response_model=List[dict])
async def scrape_linkedin_jobs(
    input_data: LinkedInJobsInput,
    source: LinkedInSource = Depends(get_linkedin_source)
):
    """
    Scrape jobs from LinkedIn using the LinkedIn Job Scraper actor.

    Args:
        input_data: Search parameters for scraping LinkedIn jobs
        source: LinkedInSource instance injected via dependency

    Returns:
        List of job dictionaries
    """
    return await source.scrape(input_data.model_dump(exclude_none=True))
