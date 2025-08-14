from __future__ import annotations
import asyncio, json
from typing import Any, AsyncIterator
import websockets  # type: ignore
from .errors import DexScreenerConnectionError

class AsyncStreamClient:
    """WebSocket client with auto-reconnect/backoff.

Provide a working `ws_url` if available.
"""

    def __init__(self, ws_url: str, *, backoff_factor: float = 1.5, max_retries: int = 5) -> None:
        self.ws_url = ws_url
        self.backoff_factor = backoff_factor
        self.max_retries = max_retries

    async def _connect(self):
        return await websockets.connect(self.ws_url)

    async def subscribe(self, payload: dict) -> AsyncIterator[dict[str, Any]]:
        attempt = 0
        while True:
            try:
                async with await self._connect() as ws:
                    await ws.send(json.dumps(payload))
                    async for msg in ws:
                        try:
                            yield json.loads(msg)
                        except Exception:
                            continue
            except (OSError, websockets.ConnectionClosedError) as e:
                if attempt >= self.max_retries:
                    raise DexScreenerConnectionError("WebSocket connection failed") from e
                delay = self.backoff_factor * (2 ** attempt)
                await asyncio.sleep(delay); attempt += 1
