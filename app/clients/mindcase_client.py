"""
Mindcase API client factory.

This module provides a factory function to create the httpx client.
"""

from typing import Optional

import httpx

from app.config.settings import get_settings


async def get_client_mindcase(api_key: Optional[str] = None) -> httpx.AsyncClient:
    """
    Create the httpx client for Mindcase API.

    Args:
        api_key: Mindcase API key. If None, will load from settings.

    Returns:
        httpx.AsyncClient instance
    """
    try:
        key = api_key or get_settings().mindcase_api_key
        if not key:
            raise ValueError("Mindcase API key is required")

        headers = {"Authorization": f"Bearer {key}"}
        return httpx.AsyncClient(
            base_url="https://api.mindcase.co",
            headers=headers,
            timeout=60.0
        )
    except ValueError:
        raise
    except Exception as error:
        raise RuntimeError(f"Could not create httpx client: {error}") from error
