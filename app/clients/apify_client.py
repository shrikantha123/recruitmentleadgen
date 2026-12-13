"""
Apify client factory.

This module provides a factory function to create the Apify client.
"""

from typing import Any, Mapping, Optional

from apify_client import ApifyClientAsync

from app.config.settings import get_settings


def get_dataset_id(run: Any) -> Optional[str]:
    """Read the default dataset ID from Apify SDK object or dictionary results."""
    if isinstance(run, Mapping):
        dataset_id = run.get("defaultDatasetId") or run.get("default_dataset_id")
    else:
        dataset_id = getattr(run, "default_dataset_id", None)
    return str(dataset_id) if dataset_id else None


def get_run_id(run: Any) -> str:
    """Read the run ID from Apify SDK object or dictionary results."""
    if isinstance(run, Mapping):
        run_id = run.get("id")
    else:
        run_id = getattr(run, "id", None)
    return str(run_id) if run_id else "unknown"


async def get_client_apify(api_token: Optional[str] = None) -> ApifyClientAsync:
    """
    Create the Apify client.

    Args:
        api_token: Apify API token. If None, will load from settings.

    Returns:
        ApifyClientAsync instance
    """
    try:
        token = api_token or get_settings().apify_api_token
        if not token:
            raise ValueError("Apify API token is required")
        return ApifyClientAsync(token)
    except ValueError:
        raise
    except Exception as error:
        raise RuntimeError(f"Could not create Apify client: {error}") from error
