"""Provider clients for external APIs."""

from app.clients.apify_client import get_client_apify
from app.clients.mindcase_client import get_client_mindcase

__all__ = [
    "get_client_apify",
    "get_client_mindcase",
]
