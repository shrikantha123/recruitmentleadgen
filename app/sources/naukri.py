"""
Naukri source.

This source uses the ApifyClientAsync to scrape job data from naukri.com.
"""

import logging
from typing import Any, Dict, List, Optional

from apify_client import ApifyClientAsync

from app.clients.apify_client import get_dataset_id, get_run_id
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.logging_config import get_logger
from app.database.db import insert_for_session
from app.models.naukri_job_schema import NaukriJob
from app.services.retry_helper import retry_async
from app.services.normalizers import normalize_domain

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


class NaukriSource:
    """
    Source for scraping Naukri jobs using the ApifyClientAsync.
    """

    ACTOR_ID = "blackfalcondata/naukri-jobs-feed"

    def __init__(self, db, client: ApifyClientAsync):
        """
        Initialize the Naukri source.

        Args:
            db: Database session
            client: ApifyClientAsync instance
        """
        self.db = db
        self.client = client

    async def scrape(self, input_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Scrape jobs from naukri.com (network only, no database).

        Args:
            input_data: Dictionary with search parameters

        Returns:
            List of job dictionaries
        """
        async def _scrape():
            logger.info(f"Scraping Naukri jobs with input: {input_data}")

            run_input = {k: v for k, v in input_data.items() if v is not None}
            if "datePosted" in run_input and not isinstance(run_input["datePosted"], str):
                run_input["datePosted"] = str(run_input["datePosted"])

            run = await self.client.actor(self.ACTOR_ID).call(
                run_input=run_input
            )

            dataset_id = get_dataset_id(run)
            if not dataset_id:
                raise ValueError(f"Run {get_run_id(run)} has no default dataset")

            items = []
            async for item in self.client.dataset(dataset_id).iterate_items():
                items.append(item)

            logger.info(f"Retrieved {len(items)} jobs from Naukri")
            return items

        return await retry_async(_scrape, label="Naukri scrape")

    def map_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map raw Naukri item to table columns.

        Args:
            item: Raw item from Naukri API

        Returns:
            Dictionary with mapped fields
        """
        company_id = _get_item_field(item, "companyId")
        try:
            naukri_company_id = int(company_id) if company_id is not None else None
        except (TypeError, ValueError):
            logger.warning("Ignoring non-numeric Naukri company ID")
            naukri_company_id = None

        return {
            "job_id": str(_get_item_field(item, "jobId", "id") or "")[:64],
            "title": _get_item_field(item, "title", "jobTitle"),
            "job_url": _get_item_field(
                item, "portalUrl", "jobUrl", "applyRedirectUrl", "url"
            ),
            "company_name": _get_item_field(item, "companyName", "company"),
            "naukri_company_id": naukri_company_id,
            "company_website": _get_item_field(
                item, "companyWebsite", "companyWebsiteUrl"
            ),
            "company_domain": normalize_domain(
                _get_item_field(item, "companyWebsite", "companyWebsiteUrl")
            ),
            "location": _get_item_field(item, "location"),
            "experience": _get_item_field(item, "experienceText", "experience"),
            "salary": _get_item_field(item, "salary"),
            "skills": ", ".join(
                str(skill)
                for skill in _get_item_field(item, "skills", "keySkills")
            )
            if isinstance(_get_item_field(item, "skills", "keySkills"), list)
            else _get_item_field(item, "skills", "keySkills"),
            "posted_date": _get_item_field(
                item, "createdDate", "postedDate", "postedAt"
            ),
            "posted_at": _get_item_field(
                item, "createdDate", "postedAt", "postedDate"
            ),
            "is_consultant": bool(
                _get_item_field(item, "consultant", "isConsultant")
            ),
            "raw": item,
        }

    async def add(self, run_id: int, items: List[Dict[str, Any]]) -> int:
        """
        Map and bulk-insert items, skipping duplicates.

        Args:
            run_id: Pipeline run ID
            items: List of raw items from scrape

        Returns:
            Number of items saved
        """
        if not items:
            return 0

        mapped = [self.map_item(item) for item in items]
        for m in mapped:
            m["pipeline_run_id"] = run_id

        stmt = insert_for_session(self.db, NaukriJob).values(mapped)
        stmt = stmt.on_conflict_do_nothing(
            index_elements=["pipeline_run_id", "job_id"]
        )

        result = await self.db.execute(stmt)
        await self.db.flush()

        return result.rowcount

    async def get_by_run(self, run_id: int) -> List[NaukriJob]:
        """
        Get all Naukri jobs for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            List of NaukriJob objects
        """
        stmt = select(NaukriJob).where(NaukriJob.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def delete_by_run(self, run_id: int) -> int:
        """
        Delete all Naukri jobs for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            Number of rows deleted
        """
        stmt = delete(NaukriJob).where(NaukriJob.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.rowcount
