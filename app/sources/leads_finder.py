"""
Leads Finder source.

This source uses the ApifyClientAsync to find B2B contacts.
"""

import logging
from typing import Any, Dict, List, Optional

from apify_client import ApifyClientAsync

from app.clients.apify_client import get_dataset_id, get_run_id
from sqlalchemy import String, select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.logging_config import get_logger
from app.models.enriched_lead_schema import EnrichedLead
from app.models.mindcase_founder_schema import MindcaseFounder
from app.services.retry_helper import retry_async
from app.services.normalizers import (
    normalize_domain,
    normalize_linkedin_url,
    normalize_lead_key,
)

logger = get_logger(__name__)


def _get_item_field(item: Dict[str, Any], *names: str) -> Any:
    """Read actor fields without depending on casing or separators."""
    normalized_item = {
        "".join(character.lower() for character in key if character.isalnum()): value
        for key, value in item.items()
    }
    for name in names:
        key = "".join(
            character.lower() for character in name if character.isalnum()
        )
        value = normalized_item.get(key)
        if value is not None and value != "":
            return value
    return None


def _is_lead_record(item: Dict[str, Any]) -> bool:
    """Reject actor status/error records that are not actual contact results."""
    has_full_name = _get_item_field(item, "fullName", "name")
    has_email = _get_item_field(item, "email", "workEmail")
    has_linkedin = _get_item_field(item, "linkedinUrl", "linkedin")
    has_first_and_last_name = (
        _get_item_field(item, "firstName")
        and _get_item_field(item, "lastName")
    )
    return bool(
        has_full_name or has_email or has_linkedin or has_first_and_last_name
    )


class LeadsFinderSource:
    """
    Source for finding B2B leads using the ApifyClientAsync.
    """

    ACTOR_ID = "olympus/b2b-leads-finder"
    MIN_MAX_RESULTS = 100

    def __init__(self, db, client: ApifyClientAsync):
        """
        Initialize the Leads Finder source.

        Args:
            db: Database session
            client: ApifyClientAsync instance
        """
        self.db = db
        self.client = client

    async def scrape(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Find B2B leads using olympus/b2b-leads-finder (independent of other sources).

        Args:
            filters: Search filters (role, country, state, employee_size, industry, max_results)

        Returns:
            List of lead dictionaries with contact and company information
        """
        async def _scrape():
            key_map = {
                "role": "jobTitles",
                "country": "countries",
                "state": "states",
                "employee_size": "companyEmployeeSize",
                "industry": "industries",
                "max_results": "maxResults",
                "contact_job_title": "jobTitles",
                "seniority_level": "seniority",
                "functional_level": "departments",
                "contact_location": "countries",
                "company_industry": "industries",
                "company_keywords": "keywords",
                "company_not_keywords": "excludeKeywords",
                "fetch_count": "maxResults",
            }
            input_data: Dict[str, Any] = {
                "maxResults": self.MIN_MAX_RESULTS,
            }
            for k, v in filters.items():
                if v is None or v == [] or v == "" or k in ("company_domain", "email_status", "company_not_industry"):
                    continue
                mapped_key = key_map.get(k, k)
                input_data[mapped_key] = v

            input_data["maxResults"] = max(
                self.MIN_MAX_RESULTS,
                int(input_data.get("maxResults", self.MIN_MAX_RESULTS)),
            )
            logger.info(f"Finding leads with input: {input_data}")

            run = await self.client.actor(self.ACTOR_ID).call(
                run_input=input_data
            )

            dataset_id = get_dataset_id(run)
            if not dataset_id:
                raise ValueError(f"Run {get_run_id(run)} has no default dataset")

            items = []
            async for item in self.client.dataset(dataset_id).iterate_items():
                if _is_lead_record(item):
                    items.append(item)
                else:
                    logger.warning(
                        "Ignoring a Leads Finder dataset item without contact data"
                    )

            logger.info(f"Retrieved {len(items)} leads")
            return items

        return await retry_async(_scrape, label="Leads Finder scrape")

    def map_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map raw lead item to table columns.

        Args:
            item: Raw item from Leads Finder API

        Returns:
            Dictionary with mapped fields
        """
        location = _get_item_field(item, "location")
        loc = location if isinstance(location, dict) else {}
        company = _get_item_field(item, "company", "organization")
        company = company if isinstance(company, dict) else {}
        first_name = _get_item_field(item, "firstName")
        last_name = _get_item_field(item, "lastName")
        full_name = _get_item_field(item, "fullName", "name")
        if not full_name and (first_name or last_name):
            full_name = " ".join(
                name for name in (first_name, last_name) if name
            )
        mapped = {
            "full_name": full_name,
            "job_title": _get_item_field(item, "jobTitle", "title"),
            "company_name": (
                company.get("name")
                or _get_item_field(item, "companyName", "organizationName")
            ),
            "company_domain": normalize_domain(
                company.get("website")
                or _get_item_field(
                    item, "companyWebsite", "companyWebsiteUrl", "domain"
                )
            ),
            "source_company_id": (
                company.get("id")
                or _get_item_field(item, "companyId", "organizationId")
            ),
            "seniority_level": _get_item_field(
                item, "seniority", "seniorityLevel"
            ),
            "functional_level": _get_item_field(
                item, "functionalLevel", "department"
            ),
            "email": _get_item_field(item, "email", "workEmail"),
            "email_status": _get_item_field(item, "emailType", "emailStatus"),
            "personal_email": _get_item_field(item, "personalEmail"),
            "phone": _get_item_field(
                item, "phone", "phoneNumber", "mobileNumber"
            ),
            "linkedin_url": normalize_linkedin_url(
                _get_item_field(item, "linkedinUrl", "linkedin")
            ),
            "city": loc.get("city") or _get_item_field(item, "city"),
            "country": loc.get("country") or _get_item_field(item, "country"),
            "raw": item,
        }
        # The actor can return numbers (e.g. companyId) for text columns,
        # which asyncpg rejects.
        for column in EnrichedLead.__table__.columns:
            value = mapped.get(column.name)
            if isinstance(column.type, String) and value is not None:
                mapped[column.name] = str(value)
        return mapped

    def make_lead_key(self, lead: Dict[str, Any]) -> str:
        """
        Generate a unique lead key for deduplication.

        Args:
            lead: Lead dictionary

        Returns:
            Normalized lead key
        """
        return normalize_lead_key(
            linkedin_url=lead.get("linkedin_url"),
            email=lead.get("email"),
            name=lead.get("full_name"),
            company=lead.get("company_name")
        )

    async def add(self, run_id: int, items: List[Dict[str, Any]]) -> int:
        """
        Map and bulk-insert leads, merging duplicates.

        Args:
            run_id: Pipeline run ID
            company_id: Company ID
            items: List of raw lead items from scrape

        Returns:
            Number of leads saved
        """
        if not items:
            return 0

        leads_by_key: Dict[str, Dict[str, Any]] = {}

        for item in items:
            mapped = self.map_item(item)
            lead_key = self.make_lead_key(mapped)
            if not lead_key:
                logger.warning(
                    "Skipping enrichment result with no name, email, or LinkedIn profile"
                )
                continue

            if lead_key in leads_by_key:
                existing_mapped = leads_by_key[lead_key]
                for key, value in mapped.items():
                    if value is not None:
                        existing_mapped[key] = value
            else:
                leads_by_key[lead_key] = mapped

        saved_count = 0
        for lead_key, mapped in leads_by_key.items():
            # Check if lead already exists for this company
            existing = (await self.db.execute(
                select(EnrichedLead).where(
                    EnrichedLead.pipeline_run_id == run_id,
                    EnrichedLead.lead_key == lead_key
                )
            )).scalar_one_or_none()

            if existing:
                # Update existing lead with new data
                existing.pipeline_run_id = run_id
                for key, value in mapped.items():
                    if value is not None:
                        setattr(existing, key, value)
                existing.source = existing.source or "leads_finder"
                saved_count += 1
            else:
                # Insert new lead
                valid_cols = set(EnrichedLead.__table__.columns.keys())
                lead_data = {
                    "pipeline_run_id": run_id,
                    "lead_key": lead_key,
                    **{k: v for k, v in mapped.items() if k in valid_cols}
                }
                lead_data["source"] = lead_data.get("source") or "leads_finder"
                lead = EnrichedLead(**lead_data)
                self.db.add(lead)
                saved_count += 1

        await self.db.flush()
        return saved_count

    async def add_founders_as_leads(self, run_id: int) -> int:
        """
        Add Mindcase founders as leads with source="mindcase_founder".

        Merges if the same person was already found.

        Args:
            run_id: Pipeline run ID

        Returns:
            Number of leads saved
        """
        # Get all founders for this run with their company info
        stmt = select(MindcaseFounder, MindcaseFounder.mindcase_company_pk).where(
            MindcaseFounder.pipeline_run_id == run_id
        )
        result = (await self.db.execute(stmt)).all()

        saved_count = 0

        for founder, company_pk in result:
            # Get the company_id from the MindcaseCompany
            from app.models.mindcase_company_schema import MindcaseCompany
            mc = (await self.db.execute(
                select(MindcaseCompany).where(MindcaseCompany.id == company_pk)
            )).scalar_one_or_none()

            if not mc:
                logger.warning("Skipping founder without a related company")
                continue

            lead_data = {
                "full_name": founder.full_name,
                "linkedin_url": founder.linkedin_url,
                "job_title": founder.now_title,
                "company_name": mc.name,
                "company_domain": mc.domain,
                "company_id": mc.company_id,
                "source_company_id": mc.mindcase_company_id,
                "source": "mindcase_founder",
                "raw": founder.raw,
            }

            lead_key = self.make_lead_key(lead_data)

            existing = (await self.db.execute(
                select(EnrichedLead).where(
                    EnrichedLead.pipeline_run_id == run_id,
                    EnrichedLead.lead_key == lead_key
                )
            )).scalar_one_or_none()

            if existing:
                # Update existing lead
                existing.pipeline_run_id = run_id
                for key, value in lead_data.items():
                    if value is not None:
                        setattr(existing, key, value)
                existing.founder_id = founder.id
                saved_count += 1
            else:
                # Insert new lead
                new_lead = EnrichedLead(
                    pipeline_run_id=run_id,
                    company_id=mc.company_id,
                    founder_id=founder.id,
                    lead_key=lead_key,
                    **lead_data
                )
                self.db.add(new_lead)
                saved_count += 1

        await self.db.flush()
        return saved_count

    async def get_by_run(self, run_id: int) -> List[EnrichedLead]:
        """
        Get all enriched leads for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            List of EnrichedLead objects
        """
        stmt = select(EnrichedLead).where(EnrichedLead.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def delete_by_run(self, run_id: int) -> int:
        """
        Delete all enriched leads for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            Number of rows deleted
        """
        stmt = delete(EnrichedLead).where(EnrichedLead.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.rowcount
