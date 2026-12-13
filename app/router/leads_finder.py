"""
Router for Leads Finder endpoint.
"""

from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_leads_finder_source
from app.models.enriched_lead_schema import EnrichedLead
from app.schemas.leads_finder import LeadsFinderInput
from app.sources.leads_finder import LeadsFinderSource

router = APIRouter(prefix="/leads-finder", tags=["Leads Finder"])


class ContactedUpdate(BaseModel):
    contacted: bool


@router.post("/find-leads", response_model=List[dict])
async def find_leads(
    input_data: LeadsFinderInput,
    source: LeadsFinderSource = Depends(get_leads_finder_source)
):
    """
    Find B2B leads using the Leads Finder actor.

    Args:
        input_data: Search parameters for finding leads
        source: LeadsFinderSource instance injected via dependency

    Returns:
        List of lead dictionaries with contact and company information
    """
    return await source.scrape(input_data.model_dump(exclude_none=True))


@router.patch("/{lead_id}/contacted", response_model=Dict[str, Any])
async def update_lead_contacted(
    lead_id: int,
    body: ContactedUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Toggle or set the contacted status of a lead."""
    result = await db.execute(select(EnrichedLead).where(EnrichedLead.id == lead_id))
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead.contacted = body.contacted
    await db.commit()
    return {"id": lead.id, "contacted": lead.contacted}
