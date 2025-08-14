# dexscreener-sdk (Pro)

**Features**

- Fully typed (PEP 561 + `py.typed`)
- Sync + Async clients (shared base)
- Advanced exceptions + rate limit awareness (respects `Retry-After`)
- Optional caching (LRU; ready for `requests-cache`)
- Streaming (WebSocket) client with auto-reconnect
- Exports: CSV / JSON / Markdown / optional Pandas DataFrame
- Bulk helpers + async throttling
- Env/.env config
- Rich CLI (tables/json/raw)
- Telemetry (latency, counts, cache hits)
- Plugin system for custom transforms
- CI (mypy, ruff, pytest)

## Install
```bash
pip install dexscreener-sdk
# extras
pip install dexscreener-sdk[data,requests_cache]
```

## Quickstart
```python
from dexscreener import DexScreenerAPI
api = DexScreenerAPI()
res = api.search_pairs("WETH")            # returns Pydantic model
print(res.pairs[0])                       # pretty print a Pair
print(res.pairs[0].social_links())        # socials dict
print(res.pairs[0].market_summary())      # price/liquidity/vol summary
```

### Async
```python
import asyncio
from dexscreener import AsyncDexScreenerAPI

async def main():
    api = AsyncDexScreenerAPI()
    res = await api.search_pairs("WETH")
    for p in res.pairs:
        print(p)

asyncio.run(main())
```

### CLI
```bash
dexscreener-cli search "WETH" --format table
dexscreener-cli get-pair ethereum 0xPAIRADDR --format json
dexscreener-cli tokens 0xTOKENADDR1,0xTOKENADDR2 --format table
```

### Streaming
```python
import asyncio
from dexscreener.streaming import AsyncStreamClient

async def main():
    client = AsyncStreamClient(ws_url="wss://your-ws.example")  # supply endpoint if available
    async for msg in client.subscribe({"op": "subscribe", "channel": "pairs"}):
        print(msg)

asyncio.run(main())
```

### Exports
```python
from dexscreener.exporters import dicts_to_csv, dicts_to_markdown_table
rows = [p.to_dict() for p in res.pairs]
print(dicts_to_markdown_table(rows))
```

### Metrics
```python
print(api.metrics_snapshot())  # {'request_count':..., 'avg_latency_ms':...}
```

## Configuration
Loaded automatically from `.env` if present:
- `DEXSCREENER_BASE_URL` (default: `https://api.dexscreener.com`)
- `DEXSCREENER_TIMEOUT` (default: `10`)
- `DEXSCREENER_MAX_RETRIES` (default: `3`)
- `DEXSCREENER_BACKOFF_FACTOR` (default: `1.5`)
- `DEXSCREENER_API_KEY` (for future/private endpoints)

## Contributing
- Run `ruff`, `mypy`, `pytest` locally.
- Submit PRs with tests.

## License
MIT
