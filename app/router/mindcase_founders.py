"""
Router for Mindcase Founders endpoint.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_mindcase_source
from app.schemas.mindcase import MindcaseFoundersInput
from app.sources.mindcase import MindcaseSource

router = APIRouter(prefix="/mindcase", tags=["Mindcase"])


@router.post("/founders", response_model=List[dict])
async def get_founders(
    input_data: MindcaseFoundersInput,
    source: MindcaseSource = Depends(get_mindcase_source)
):
    """
    Retrieve founder information from Mindcase API.

    Args:
        input_data: Search parameters for founders
        source: MindcaseSource instance injected via dependency

    Returns:
        List of founder dictionaries with employment information
    """
    if not input_data.companyIds:
        raise HTTPException(
            status_code=422,
            detail="companyIds must contain at least one company ID",
        )
    filters = input_data.model_dump(
        exclude_none=True, exclude_unset=True, exclude={"companyIds"}
    )
    return await source.scrape_founders(input_data.companyIds, filters)
