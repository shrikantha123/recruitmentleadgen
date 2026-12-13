"""
Router for Naukri endpoint.
"""

from typing import List

from fastapi import APIRouter, Depends

from app.dependencies import get_naukri_source
from app.schemas.naukri import NaukriJobsInput
from app.sources.naukri import NaukriSource

router = APIRouter(prefix="/naukri", tags=["Naukri"])


@router.post("/scrape-jobs", response_model=List[dict])
async def scrape_naukri_jobs(
    input_data: NaukriJobsInput,
    source: NaukriSource = Depends(get_naukri_source)
):
    """
    Scrape jobs from naukri.com using the Naukri Jobs Feed actor.

    Args:
        input_data: Search parameters for scraping Naukri jobs
        source: NaukriSource instance injected via dependency

    Returns:
        List of job dictionaries
    """
    return await source.scrape(input_data.model_dump(exclude_none=True))
