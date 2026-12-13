"""
Dependency functions for FastAPI endpoints.

This module provides dependency functions that inject source instances
with their required clients and database sessions.
"""

from fastapi import Depends, Request

from app.database.db import get_db
from app.sources.leads_finder import LeadsFinderSource
from app.sources.linkedin import LinkedInSource
from app.sources.mindcase import MindcaseSource
from app.sources.naukri import NaukriSource
from app.sources.runs import RunSource


async def get_linkedin_source(
    request: Request,
    db=Depends(get_db)
) -> LinkedInSource:
    """
    Dependency that provides a LinkedInSource instance.

    Args:
        request: FastAPI request object
        db: Database session injected via Depends(get_db)

    Returns:
        LinkedInSource instance with apify client and db session
    """
    apify_client = request.app.state.apify_client
    return LinkedInSource(db=db, client=apify_client)


async def get_naukri_source(
    request: Request,
    db=Depends(get_db)
) -> NaukriSource:
    """
    Dependency that provides a NaukriSource instance.

    Args:
        request: FastAPI request object
        db: Database session injected via Depends(get_db)

    Returns:
        NaukriSource instance with apify client and db session
    """
    apify_client = request.app.state.apify_client
    return NaukriSource(db=db, client=apify_client)


async def get_mindcase_source(
    request: Request,
    db=Depends(get_db)
) -> MindcaseSource:
    """
    Dependency that provides a MindcaseSource instance.

    Args:
        request: FastAPI request object
        db: Database session injected via Depends(get_db)

    Returns:
        MindcaseSource instance with mindcase client and db session
    """
    mindcase_client = request.app.state.mindcase_client
    return MindcaseSource(db=db, client=mindcase_client)


async def get_leads_finder_source(
    request: Request,
    db=Depends(get_db)
) -> LeadsFinderSource:
    """
    Dependency that provides a LeadsFinderSource instance.

    Args:
        request: FastAPI request object
        db: Database session injected via Depends(get_db)

    Returns:
        LeadsFinderSource instance with apify client and db session
    """
    apify_client = request.app.state.apify_client
    return LeadsFinderSource(db=db, client=apify_client)


async def get_run_source(db=Depends(get_db)) -> RunSource:
    """
    Dependency that provides a RunSource instance.

    Args:
        db: Database session injected via Depends(get_db)

    Returns:
        RunSource instance with db session
    """
    return RunSource(db=db)
