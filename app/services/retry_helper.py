"""
Retry helper with exponential backoff for transient errors.
"""

import asyncio
import random
import logging
from typing import Callable, Type, Tuple, Any, Optional

import httpx
from sqlalchemy.exc import OperationalError

from app.config.logging_config import get_logger

logger = get_logger(__name__)


# Transient errors that should be retried
TRANSIENT_ERROR_TYPES: Tuple[Type[Exception], ...] = (
    httpx.RequestError,
    OperationalError,
)

# HTTP status codes that should be retried
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def is_transient_error(error: Exception) -> bool:
    """
    Check if an error is transient and should be retried.

    Args:
        error: The exception to check

    Returns:
        True if the error is transient, False otherwise
    """
    # Check error type
    if isinstance(error, TRANSIENT_ERROR_TYPES):
        return True

    # Check HTTP status codes
    if isinstance(error, httpx.HTTPStatusError):
        return error.response.status_code in RETRYABLE_STATUS_CODES

    return False


async def retry_async(
    func: Callable,
    *,
    attempts: int = 3,
    base_delay: float = 2.0,
    max_delay: float = 30.0,
    retry_on: Optional[Tuple[Type[Exception], ...]] = None,
    label: str = "operation"
) -> Any:
    """
    Execute an async function with exponential backoff retry.

    Args:
        func: Async function to execute
        attempts: Maximum number of attempts (including first try)
        base_delay: Base delay in seconds for exponential backoff
        max_delay: Maximum delay in seconds
        retry_on: Tuple of exception types to retry on (default: uses is_transient_error)
        label: Label for logging purposes

    Returns:
        The result of the function call

    Raises:
        The last exception if all attempts fail
    """
    last_error = None

    for attempt in range(1, attempts + 1):
        try:
            result = await func()
            if attempt > 1:
                logger.info(f"{label}: succeeded on attempt {attempt}/{attempts}")
            return result

        except Exception as e:
            last_error = e

            # Check if we should retry this error
            should_retry = retry_on is not None and isinstance(e, retry_on)
            if retry_on is None:
                should_retry = is_transient_error(e)

            if not should_retry:
                logger.error(f"{label}: permanent error on attempt {attempt}/{attempts}: {e}")
                raise

            # Don't retry on last attempt
            if attempt >= attempts:
                logger.error(f"{label}: failed after {attempts} attempts: {e}")
                raise

            # Calculate delay with exponential backoff and jitter
            delay = min(base_delay * (2 ** (attempt - 1)), max_delay)
            jitter = random.uniform(0.5, 1.5)
            actual_delay = delay * jitter

            logger.warning(
                f"{label}: transient error on attempt {attempt}/{attempts}: {e}. "
                f"Retrying in {actual_delay:.2f}s"
            )
            await asyncio.sleep(actual_delay)

    # This should never be reached, but just in case
    raise last_error if last_error else RuntimeError("Retry failed with no error recorded")
