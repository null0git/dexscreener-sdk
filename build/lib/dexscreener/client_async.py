from __future__ import annotations
import asyncio
from typing import Any, AsyncIterator, Dict

import aiohttp

from .http import BaseClient, _sleep_backoff
from .errors import DexScreenerTimeoutError, DexScreenerConnectionError, DexScreenerRequestError, DexScreenerRateLimitError
from .models import PairsResponse, TokenProfilesResponse, BoostsResponse

class AsyncDexScreenerAPI(BaseClient):
    """Asynchronous client for DexScreener API (aiohttp)."""
    async def _get(self, endpoint: str) -> Dict[str, Any]:
        url = self._build_url(self.base_url, endpoint)
        attempt = 0
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        while True:
            try:
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.get(url) as resp:
                        text = await resp.text()
                        try:
                            self._handle_status(resp.status, endpoint, headers=resp.headers, text=text)
                        except DexScreenerRateLimitError as e:
                            retry_after = float(e.details.get("retry_after", 0.0)) if e.details else 0.0
                            delay = retry_after if retry_after > 0 else _sleep_backoff(attempt, self.backoff_factor)
                            if attempt >= self.max_retries: raise
                            attempt += 1
                            await asyncio.sleep(delay); continue
                        return await resp.json()
            except asyncio.TimeoutError as e:
                raise DexScreenerTimeoutError("Request timed out", endpoint=endpoint) from e
            except aiohttp.ClientConnectorError as e:
                raise DexScreenerConnectionError("Connection error", endpoint=endpoint) from e
            except aiohttp.ClientError as e:
                raise DexScreenerRequestError("Client error", endpoint=endpoint) from e

    async def latest_token_profiles(self, *, raw: bool = False) -> TokenProfilesResponse | Dict[str, Any]:
        data = await self._get("/token-profiles/latest/v1")
        return data if raw else TokenProfilesResponse.model_validate(data)

    async def latest_token_boosts(self, *, raw: bool = False) -> BoostsResponse | Dict[str, Any]:
        data = await self._get("/token-boosts/latest/v1")
        return data if raw else BoostsResponse.model_validate(data)

    async def top_token_boosts(self, *, raw: bool = False) -> BoostsResponse | Dict[str, Any]:
        data = await self._get("/token-boosts/top/v1")
        return data if raw else BoostsResponse.model_validate(data)

    async def token_orders(self, chain_id: str, token_address: str) -> Dict[str, Any]:
        return await self._get(f"/orders/v1/{chain_id}/{token_address}")

    async def get_pair(self, chain_id: str, pair_id: str, *, raw: bool = False) -> PairsResponse | Dict[str, Any]:
        data = await self._get(f"/latest/dex/pairs/{chain_id}/{pair_id}")
        return data if raw else PairsResponse.model_validate(data)

    async def search_pairs(self, query: str, *, raw: bool = False) -> PairsResponse | Dict[str, Any]:
        data = await self._get(f"/latest/dex/search?q={query}")
        return data if raw else PairsResponse.model_validate(data)

    async def get_pairs_by_token(self, token_addr_or_addrs: str, *, raw: bool = False) -> PairsResponse | Dict[str, Any]:
        data = await self._get(f"/latest/dex/tokens/{token_addr_or_addrs}")
        return data if raw else PairsResponse.model_validate(data)

    async def stream_search(self, query: str) -> AsyncIterator[Dict[str, Any]]:
        data = await self.search_pairs(query, raw=True)
        for p in data.get("pairs", []):
            yield p

    async def get_pairs_bulk(self, chain_id: str, pair_ids: list[str], *, raw: bool = False, concurrency: int = 5):
        sem = asyncio.Semaphore(concurrency)
        results = []
        async def worker(pid: str):
            async with sem:
                data = await self.get_pair(chain_id, pid, raw=True)
                results.extend(data.get("pairs", []))
        await asyncio.gather(*[worker(pid) for pid in pair_ids])
        payload = {"pairs": results}
        return payload if raw else PairsResponse.model_validate(payload)

    def metrics_snapshot(self) -> dict:
        return self.metrics.snapshot()
