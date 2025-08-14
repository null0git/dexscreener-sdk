from __future__ import annotations
import json
import logging
from typing import Any, Dict, Optional, Mapping

from .errors import (
    DexScreenerAuthError, DexScreenerDataError, DexScreenerNotFoundError,
    DexScreenerRateLimitError, DexScreenerResponseError, DexScreenerServerError
)
from .config import SETTINGS
from .cache import EndpointCache
from .telemetry import Metrics

logger = logging.getLogger("dexscreener")

def _sleep_backoff(attempt: int, base: float) -> float:
    return base * (2 ** attempt)

class BaseClient:
    """Common logic shared by sync and async clients."""
    def __init__(
        self,
        *,
        base_url: Optional[str] = None,
        timeout: Optional[int] = None,
        max_retries: Optional[int] = None,
        backoff_factor: Optional[float] = None,
        cache: Optional[EndpointCache] = None,
        enable_logging: bool = False,
    ) -> None:
        self.base_url = (base_url or SETTINGS.base_url).rstrip("/")
        self.timeout = timeout or SETTINGS.timeout
        self.max_retries = max_retries if max_retries is not None else SETTINGS.max_retries
        self.backoff_factor = backoff_factor if backoff_factor is not None else SETTINGS.backoff_factor
        self.cache = cache
        logger.setLevel(logging.DEBUG if enable_logging else logging.INFO)
        self.metrics = Metrics()
        self._transforms = {}  # endpoint -> callable

    def register_transform(self, endpoint: str, fn) -> None:
        self._transforms[endpoint] = fn

    def _apply_transform(self, endpoint: str, data: Any) -> Any:
        fn = self._transforms.get(endpoint)
        return fn(data) if fn else data

    @staticmethod
    def _build_url(base_url: str, endpoint: str) -> str:
        return f"{base_url}{endpoint}"

    @staticmethod
    def _handle_status(
        status_code: int,
        endpoint: str,
        *,
        text: Optional[str] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> None:
        if status_code == 200:
            return
        if status_code == 404:
            raise DexScreenerNotFoundError("Resource not found", status_code=404, endpoint=endpoint)
        if status_code in (401, 403):
            raise DexScreenerAuthError("Unauthorized or forbidden", status_code=status_code, endpoint=endpoint)
        if status_code == 429:
            retry_after = 0.0
            if headers and "Retry-After" in headers:
                try: retry_after = float(headers["Retry-After"])
                except Exception: retry_after = 0.0
            raise DexScreenerRateLimitError("Rate limit exceeded", status_code=429, endpoint=endpoint, details={"retry_after": retry_after})
        if 500 <= status_code < 600:
            raise DexScreenerServerError("Server error", status_code=status_code, endpoint=endpoint)
        raise DexScreenerResponseError(f"Unexpected status {status_code}", status_code=status_code, endpoint=endpoint, response_body=text)

    @staticmethod
    def _parse_json(body: str, endpoint: str) -> Any:
        try: return json.loads(body)
        except Exception as e: raise DexScreenerDataError("Malformed JSON response", endpoint=endpoint) from e
