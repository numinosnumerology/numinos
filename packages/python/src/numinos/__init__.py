"""NUMINOS Numerology API - Python SDK.

1 runtime dependency: httpx. Sync (`NuminosClient`) and async
(`AsyncNuminosClient`) clients share configuration and error types.

Usage:
    from numinos import NuminosClient
    client = NuminosClient("nmk_your_key_here")
    result = client.full_profile(full_name="Ada Lovelace", birth_date="1815-12-10")
"""

from .client import (
    NuminosApiError,
    NuminosClient,
)
from .errors import RECHARGE_OPTIONS
from .async_client import AsyncNuminosClient

DEFAULT_BASE_URL = "https://ejobcpsqursnucmhzzzf.supabase.co/functions/v1/numinos-api"

__all__ = [
    "AsyncNuminosClient",
    "DEFAULT_BASE_URL",
    "NuminosApiError",
    "NuminosClient",
    "RECHARGE_OPTIONS",
]
__version__ = "1.0.0"
