"""NUMINOS Numerology API - Python SDK.

1 runtime dependency: httpx. Sync (`NuminosClient`) and async
(`AsyncNuminosClient`) clients share configuration, checks and error types.

Usage:
    from numinos import NuminosClient
    client = NuminosClient("nmk_your_key_here")
    result = client.full_profile(full_name="Ada Lovelace", birth_date="1815-12-10")
"""

from ._core import DEFAULT_BASE_URL, __version__
from .async_client import AsyncNuminosClient
from .client import NuminosClient
from .errors import RECHARGE_OPTIONS, NuminosApiError, NuminosValidationError

__all__ = [
    "AsyncNuminosClient",
    "DEFAULT_BASE_URL",
    "NuminosApiError",
    "NuminosClient",
    "NuminosValidationError",
    "RECHARGE_OPTIONS",
    "__version__",
]
