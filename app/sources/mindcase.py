"""
Mindcase source.

This source uses the httpx.AsyncClient to retrieve Indian startup
funding data and founder information.
"""

import logging
from typing import Any, Dict, List, Optional, Tuple

import httpx
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.logging_config import get_logger
from app.config.settings import get_settings
from app.database.db import insert_for_session
from app.models.mindcase_company_schema import MindcaseCompany
from app.models.mindcase_founder_schema import MindcaseFounder
from app.services.retry_helper import retry_async
from app.services.normalizers import normalize_domain, normalize_linkedin_url

logger = get_logger(__name__)
settings = get_settings()


def _get_response_field(item: Dict[str, Any], *names: str) -> Any:
    """Read API fields regardless of capitalization, spaces, or underscores."""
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


class MindcaseSource:
    """
    Source for retrieving Mindcase data using the httpx.AsyncClient.
    """

    def __init__(self, db, client: httpx.AsyncClient):
        """
        Initialize the Mindcase source.

        Args:
            db: Database session
            client: httpx.AsyncClient instance
        """
        self.db = db
        self.client = client

    def map_company_item(self, run_id: int, item: Dict[str, Any]) -> Dict[str, Any]:
        """Map a Mindcase company response to the persisted company columns."""
        mc_id = str(
            _get_response_field(item, "id")
            or _get_response_field(item, "companyId")
            or ""
        )[:128]
        return {
            "pipeline_run_id": run_id,
            "mindcase_company_id": mc_id,
            "name": _get_response_field(item, "name", "company"),
            "website": _get_response_field(item, "website"),
            "domain": normalize_domain(_get_response_field(item, "website")),
            "linkedin_url": normalize_linkedin_url(
                _get_response_field(
                    item, "linkedin", "companyLinkedin", "linkedinUrl"
                )
            ),
            "status": _get_response_field(item, "status"),
            "sector": _get_response_field(item, "sector"),
            "total_raised_usd": _get_response_field(
                item, "totalRaisedUsd", "totalRaised"
            ),
            "last_round_stage": _get_response_field(item, "lastRoundStage"),
            "raw": item,
        }

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        wait: bool = False
    ) -> Dict[str, Any]:
        """
        Make an async HTTP request to the Mindcase API.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            params: Query parameters
            json_data: JSON body for POST requests
            wait: If True, wait for synchronous response (?wait=true)

        Returns:
            Response data as dictionary
        """
        if wait:
            params = params or {}
            params["wait"] = "true"

        logger.debug(f"Mindcase request: {method} {endpoint}")

        if method.upper() == "POST":
            response = await self.client.post(
                endpoint,
                params=params,
                json=json_data
            )
        else:
            response = await self.client.get(
                endpoint,
                params=params
            )

        response.raise_for_status()
        data = response.json()
        return data

    async def scrape_companies(self, input_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve funded Indian companies (network only, no database).

        Args:
            input_data: Dictionary with search parameters

        Returns:
            List of company dictionaries with funding information
        """
        allowed_keys = {
            "companyIds",
            "query",
            "status",
            "sector",
            "hqCountry",
            "investor",
            "minTotalRaisedUsd",
            "lastRoundFrom",
            "lastRoundTo",
            "maxResults",
        }
        api_params: Dict[str, Any] = {}
        for key, value in input_data.items():
            if value is None:
                continue
            if key == "nameOrWebsite":
                api_params.setdefault("query", value)
            elif key == "minTotalRaised":
                api_params.setdefault("minTotalRaisedUsd", value)
            elif key == "limit":
                api_params.setdefault("maxResults", value)
            elif key in allowed_keys:
                api_params[key] = value

        async def _scrape():
            endpoint = "/v1/data/india-funding/companies/run"
            logger.info(f"Fetching funding companies with params: {api_params}")

            response = await self._request(
                "POST",
                endpoint,
                json_data={"params": api_params},
                wait=True
            )

            companies = response.get("data", [])
            logger.info(f"Retrieved {len(companies)} funding companies")
            return companies

        return await retry_async(_scrape, label="Mindcase companies scrape")

    async def scrape_founders(self, company_ids: List[str], filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Retrieve founder information for given company IDs (network only, no database).

        Founders are sent in chunks of MINDCASE_FOUNDER_CHUNK_SIZE, each call in retry_async.

        Args:
            company_ids: List of Mindcase company IDs
            filters: Additional filters for the query

        Returns:
            List of founder dictionaries with employment information
        """
        all_founders = []
        chunk_size = settings.mindcase_founder_chunk_size

        for i in range(0, len(company_ids), chunk_size):
            chunk = company_ids[i:i + chunk_size]

            async def _scrape_chunk():
                endpoint = "/v1/data/india-funding/founders/run"
                params = {**filters, "companyIds": chunk}
                logger.info(f"Fetching founders for {len(chunk)} companies")

                response = await self._request(
                    "POST",
                    endpoint,
                    json_data={"params": params},
                    wait=True
                )

                founders = response.get("data", [])
                logger.info(f"Retrieved {len(founders)} founders")
                return founders

            chunk_founders = await retry_async(_scrape_chunk, label="Mindcase founders scrape")
            all_founders.extend(chunk_founders)

        return all_founders

    async def add_companies(self, run_id: int, items: List[Dict[str, Any]]) -> int:
        """
        Bulk-insert companies, skipping duplicates.

        Args:
            run_id: Pipeline run ID
            items: List of raw company items from scrape

        Returns:
            Number of items saved
        """
        if not items:
            return 0

        mapped = [self.map_company_item(run_id, item) for item in items]

        stmt = insert_for_session(self.db, MindcaseCompany).values(mapped)
        stmt = stmt.on_conflict_do_nothing(
            index_elements=["pipeline_run_id", "mindcase_company_id"]
        )

        result = await self.db.execute(stmt)
        await self.db.flush()

        return result.rowcount

    async def add_founders(self, run_id: int, items: List[Dict[str, Any]]) -> int:
        """
        Bulk-insert founders, skipping duplicates.

        Args:
            run_id: Pipeline run ID
            items: List of raw founder items from scrape

        Returns:
            Number of items saved
        """
        if not items:
            return 0

        # Build a mapping of mindcase_company_id to our MindcaseCompany.id
        company_refs = await self.get_company_refs(run_id)
        company_id_map = {str(mc_id): db_id for db_id, mc_id in company_refs}

        mapped = []
        for item in items:
            founder_data = self.map_founder_item(run_id, item, company_id_map)
            if founder_data is None:
                continue
            mapped.append(founder_data)

        if not mapped:
            return 0

        stmt = insert_for_session(self.db, MindcaseFounder).values(mapped)
        stmt = stmt.on_conflict_do_update(
            index_elements=["mindcase_company_pk", "full_name"],
            set_={
                "pipeline_run_id": stmt.excluded.pipeline_run_id,
                "linkedin_url": stmt.excluded.linkedin_url,
                "still_at_company": stmt.excluded.still_at_company,
                "now_title": stmt.excluded.now_title,
                "now_company": stmt.excluded.now_company,
                "raw": stmt.excluded.raw,
            },
        )

        result = await self.db.execute(stmt)
        await self.db.flush()

        return result.rowcount

    def map_founder_item(
        self,
        run_id: int,
        item: Dict[str, Any],
        company_id_map: Dict[str, int],
    ) -> Optional[Dict[str, Any]]:
        """Map one Mindcase founder row to its persisted founder fields."""
        company_id = _get_response_field(item, "companyId")
        company_pk = (
            company_id_map.get(str(company_id))
            if company_id is not None
            else None
        )
        if company_pk is None:
            logger.warning(f"Skipping founder with unknown company_id: {company_id}")
            return None

        full_name = _get_response_field(item, "founder", "fullName", "name")
        if not full_name:
            logger.warning(
                f"Skipping founder with missing name for company_id: {company_id}"
            )
            return None

        still_at_company = _get_response_field(item, "stillAtCompany")
        if isinstance(still_at_company, str):
            normalized_still_at_company = still_at_company.strip().lower()
            if normalized_still_at_company in {"yes", "true", "1"}:
                still_at_company = True
            elif normalized_still_at_company in {"no", "false", "0"}:
                still_at_company = False
            else:
                still_at_company = None

        return {
            "pipeline_run_id": run_id,
            "mindcase_company_id": str(company_id),
            "mindcase_company_pk": company_pk,
            "name": full_name,
            "full_name": full_name,
            "role": _get_response_field(item, "role", "title", "nowTitle"),
            "email": _get_response_field(item, "email"),
            "linkedin_url": normalize_linkedin_url(
                _get_response_field(item, "linkedin", "linkedinUrl")
            ),
            "still_at_company": still_at_company,
            "now_title": _get_response_field(item, "nowTitle"),
            "now_company": _get_response_field(item, "nowCompany"),
            "raw": item,
        }

    async def get_company_refs(self, run_id: int) -> List[Tuple[int, str]]:
        """
        Get company references (id, mindcase_company_id) for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            List of tuples (id, mindcase_company_id)
        """
        stmt = select(
            MindcaseCompany.id,
            MindcaseCompany.mindcase_company_id
        ).where(MindcaseCompany.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        return list(result.all())

    async def get_companies(self, run_id: int) -> List[MindcaseCompany]:
        """
        Get all Mindcase companies for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            List of MindcaseCompany objects
        """
        stmt = select(MindcaseCompany).where(MindcaseCompany.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_founders(self, run_id: int) -> List[MindcaseFounder]:
        """
        Get all Mindcase founders for a run.

        Args:
            run_id: Pipeline run ID

        Returns:
            List of MindcaseFounder objects
        """
        stmt = select(MindcaseFounder).where(MindcaseFounder.pipeline_run_id == run_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def delete_by_run(self, run_id: int) -> int:
        """
        Delete all Mindcase data for a run (both companies and founders).

        Args:
            run_id: Pipeline run ID

        Returns:
            Total number of rows deleted
        """
        # Delete-founders first (due to foreign key)
        stmt_founders = delete(MindcaseFounder).where(
            MindcaseFounder.pipeline_run_id == run_id
        )
        result_founders = await self.db.execute(stmt_founders)

        stmt_companies = delete(MindcaseCompany).where(
            MindcaseCompany.pipeline_run_id == run_id
        )
        result_companies = await self.db.execute(stmt_companies)

        await self.db.flush()
        return result_founders.rowcount + result_companies.rowcount
