"""
Router for Mindcase Funding Companies endpoint.
"""

from typing import List

from fastapi import APIRouter, Depends

from app.dependencies import get_mindcase_source
from app.schemas.mindcase import MindcaseFundingInput
from app.sources.mindcase import MindcaseSource

router = APIRouter(prefix="/mindcase", tags=["Mindcase"])


@router.post("/funding-companies", response_model=List[dict])
async def get_funding_companies(
    input_data: MindcaseFundingInput,
    source: MindcaseSource = Depends(get_mindcase_source)
):
    """
    Retrieve funded Indian companies from Mindcase API.

    Args:
        input_data: Search parameters for funding companies
        source: MindcaseSource instance injected via dependency

    Returns:
        List of company dictionaries with funding information
    """
    return await source.scrape_companies(input_data.model_dump(exclude_none=True, exclude_unset=True))
