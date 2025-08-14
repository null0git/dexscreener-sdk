from __future__ import annotations
from typing import Any, Optional, Mapping

class DexScreenerAPIError(Exception):
    def __init__(
        self,
        message: str,
        *,
        status_code: Optional[int] = None,
        endpoint: Optional[str] = None,
        request_params: Optional[Mapping[str, Any]] = None,
        response_body: Optional[str] = None,
        details: Optional[Mapping[str, Any]] = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.endpoint = endpoint
        self.request_params = dict(request_params) if request_params else None
        self.response_body = response_body
        self.details = dict(details) if details else None

    def __str__(self) -> str:  # pragma: no cover
        base = super().__str__()
        parts = []
        if self.status_code is not None:
            parts.append(f"status={self.status_code}")
        if self.endpoint:
            parts.append(f"endpoint={self.endpoint}")
        if self.details:
            parts.append(f"details={self.details}")
        if parts:
            base += " (" + ", ".join(parts) + ")"
        return base

class DexScreenerRequestError(DexScreenerAPIError): ...
class DexScreenerTimeoutError(DexScreenerRequestError): ...
class DexScreenerConnectionError(DexScreenerRequestError): ...
class DexScreenerResponseError(DexScreenerAPIError): ...
class DexScreenerRateLimitError(DexScreenerResponseError): ...
class DexScreenerNotFoundError(DexScreenerResponseError): ...
class DexScreenerAuthError(DexScreenerResponseError): ...
class DexScreenerServerError(DexScreenerResponseError): ...
class DexScreenerDataError(DexScreenerAPIError): ...
class DexScreenerValidationError(DexScreenerAPIError): ...
