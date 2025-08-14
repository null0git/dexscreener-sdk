from __future__ import annotations
import time as _t
from typing import Any, Dict, Iterator

import requests

from .http import BaseClient, _sleep_backoff
from .errors import DexScreenerRequestError, DexScreenerTimeoutError, DexScreenerConnectionError, DexScreenerRateLimitError
from .models import PairsResponse, TokenProfilesResponse, BoostsResponse

class DexScreenerAPI(BaseClient):
    """Synchronous client for DexScreener API (requests)."""
    def _get(self, endpoint: str) -> Dict[str, Any]:
        url = self._build_url(self.base_url, endpoint)
        attempt = 0
        while True:
            try:
                t0 = _t.perf_counter()
                resp = requests.get(url, timeout=self.timeout)
                self.metrics.record_latency((_t.perf_counter()-t0)*1000)
                self.metrics.record_request()
            except requests.Timeout as e:
                raise DexScreenerTimeoutError("Request timed out", endpoint=endpoint) from e
            except requests.ConnectionError as e:
                raise DexScreenerConnectionError("Connection error", endpoint=endpoint) from e
            except requests.RequestException as e:
                raise DexScreenerRequestError("Request error", endpoint=endpoint) from e

            try:
                self._handle_status(resp.status_code, endpoint, headers=resp.headers, text=resp.text)
            except DexScreenerRateLimitError as e:
                retry_after = float(e.details.get("retry_after", 0.0)) if e.details else 0.0
                delay = retry_after if retry_after > 0 else _sleep_backoff(attempt, self.backoff_factor)
                if attempt >= self.max_retries: raise
                attempt += 1
                _t.sleep(delay); continue
            return resp.json()

    # Endpoints
    def latest_token_profiles(self, *, raw: bool = False) -> TokenProfilesResponse | Dict[str, Any]:
        data = self._get("/token-profiles/latest/v1")
        return data if raw else TokenProfilesResponse.model_validate(data)

    def latest_token_boosts(self, *, raw: bool = False) -> BoostsResponse | Dict[str, Any]:
        data = self._get("/token-boosts/latest/v1")
        return data if raw else BoostsResponse.model_validate(data)

    def top_token_boosts(self, *, raw: bool = False) -> BoostsResponse | Dict[str, Any]:
        data = self._get("/token-boosts/top/v1")
        return data if raw else BoostsResponse.model_validate(data)

    def token_orders(self, chain_id: str, token_address: str) -> Dict[str, Any]:
        return self._get(f"/orders/v1/{chain_id}/{token_address}")

    def get_pair(self, chain_id: str, pair_id: str, *, raw: bool = False) -> PairsResponse | Dict[str, Any]:
        data = self._get(f"/latest/dex/pairs/{chain_id}/{pair_id}")
        return data if raw else PairsResponse.model_validate(data)

    def search_pairs(self, query: str, *, raw: bool = False) -> PairsResponse | Dict[str, Any]:
        data = self._get(f"/latest/dex/search?q={query}")
        return data if raw else PairsResponse.model_validate(data)

    def get_pairs_by_token(self, token_addr_or_addrs: str, *, raw: bool = False) -> PairsResponse | Dict[str, Any]:
        data = self._get(f"/latest/dex/tokens/{token_addr_or_addrs}")
        return data if raw else PairsResponse.model_validate(data)

    # Streaming helpers
    def stream_search(self, query: str) -> Iterator[Dict[str, Any]]:
        data = self.search_pairs(query, raw=True)
        for p in data.get("pairs", []): yield p

    # Bulk helpers
    def get_pairs_bulk(self, chain_id: str, pair_ids: list[str], *, raw: bool = False):
        out = {"pairs": []}
        for pid in pair_ids:
            data = self.get_pair(chain_id, pid, raw=True)
            out["pairs"].extend(data.get("pairs", []))
        return out if raw else PairsResponse.model_validate(out)

    def metrics_snapshot(self) -> dict:
        return self.metrics.snapshot()
