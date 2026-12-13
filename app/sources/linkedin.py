"""
LinkedIn source.

This source uses the ApifyClientAsync to scrape job data from LinkedIn.
"""

import logging
from typing import Any, Dict, List, Optional

from apify_client import ApifyClientAsync

from app.clients.apify_client import get_dataset_id, get_run_id
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.logging_config import get_logger
from app.database.db import insert_for_session
from app.models.linkedin_job_schema import LinkedinJob
from app.services.retry_helper import retry_async
from app.services.normalizers import normalize_domain, normalize_linkedin_url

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


class LinkedInSource:
    """
    Source for scraping LinkedIn jobs using the ApifyClientAsync.
    """

    ACTOR_ID = "worldunboxer/rapid-linkedin-scraper"

    def __init__(self, db, client: ApifyClientAsync):
        """
        Initialize the LinkedIn source.

        Args:
            db: Database session
            client: ApifyClientAsync instance
        """
        self.db = db
        self.client = client

    async def scrape(self, input_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Scrape jobs from LinkedIn (network only, no database).

        Args:
            input_data: Dictionary with search parameters

        Returns:
            List of job dictionaries
        """
        async def _scrape():
            clean_input = {
                k: v for k, v in input_data.items()
                if v is not None and v != [] and v != ""
            }
            if "jobs_entries" in clean_input:
                clean_input["jobs_entries"] = max(1, int(clean_input["jobs_entries"]))
            logger.info(f"Scraping LinkedIn jobs with input: {clean_input}")

            run = await self.client.actor(self.ACTOR_ID).call(
                run_input=clean_input
            )

            dataset_id = get_dataset_id(run)
            if not dataset_id:
                raise ValueError(f"Run {get_run_id(run)} has no default dataset")

            items = []
            async for item in self.client.dataset(dataset_id).iterate_items():
                items.append(item)

            logger.info(f"Retrieved {len(items)} jobs from LinkedIn")
            return items

        return await retry_async(_scrape, label="LinkedIn scrape")

    def map_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map raw LinkedIn item to table columns.

        Args:
            item: Raw item from LinkedIn API

        Returns:
            Dictionary with mapped fields
        """
        job_id = _get_item_field(item, "jobId", "id")
        return {
            "job_id": str(job_id or "")[:64],
            "title": _get_item_field(item, "jobTitle", "title"),
            "job_url": _get_item_field(item, "jobUrl", "url", "link"),
            "company_name": _get_item_field(item, "companyName", "company"),
            "company_url": _get_item_field(item, "companyUrl", "companyPageUrl"),
            "company_website": _get_item_field(
                item, "companyWebsite", "companyWebsiteUrl"
            ),
            "company_domain": normalize_domain(
                _get_item_field(item, "companyWebsite", "companyWebsiteUrl")
            ),
            "location": _get_item_field(item, "location"),
            "posted_date": _get_item_field(
                item, "postedDate", "timePosted", "postedAt"
            ),
            "is_actively_hiring": bool(
                _get_item_field(item, "isActivelyHiring", "activelyHiring")
            ),
            "salary_range": _get_item_field(item, "salary", "salaryRange"),
            "num_applicants": (
                str(_get_item_field(item, "numApplicants", "applicants"))
                if _get_item_field(item, "numApplicants", "applicants") is not None
                else None
            ),
            "poster_name": _get_item_field(
                item, "jobPosterName", "posterName", "jobPoster"
            ),
            "poster_profile_url": _get_item_field(
                item, "jobPosterProfileUrl", "posterProfileUrl"
            ),
            "contact_email": _get_item_field(item, "contactEmail", "email"),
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

        stmt = insert_for_session(self.db, LinkedinJob).values(mapped)
        stmt = stmt.on_conflict_do_nothing(
            index_elements=["pipeline_run_id", "job_id"]
        )

        result = await self.db.execute(stmt)
        await self.db.flush()

        return result.rowcount

    async def get_by_run(self, run_id: int) -> List[LinkedinJob]:
        """
        Get all LinkedIn jobs for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            List of LinkedinJob objects
        """
        stmt = select(LinkedinJob).where(LinkedinJob.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def delete_by_run(self, run_id: int) -> int:
        """
        Delete all LinkedIn jobs for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            Number of rows deleted
        """
        stmt = delete(LinkedinJob).where(LinkedinJob.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        await self.db.flush()
        return result.rowcount
