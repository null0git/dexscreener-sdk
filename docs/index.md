# DexScreener SDK Docs

## Overview
A professional, typed SDK for DexScreener with sync/async clients, caching, streaming, exports, CLI, telemetry, and plugins.

## Usage Snippets

### Search
```python
from dexscreener import DexScreenerAPI
api = DexScreenerAPI()
res = api.search_pairs("WETH")
for p in res.pairs:
    print(p)  # human-friendly summary
```

### Bulk (Async throttling)
```python
import asyncio
from dexscreener import AsyncDexScreenerAPI

async def main():
    client = AsyncDexScreenerAPI()
    pairs = ["0xabc...", "0xdef...", "0xghi..."]
    res = await client.get_pairs_bulk("ethereum", pairs, concurrency=10)
    print(len(res.pairs))

asyncio.run(main())
```

### Exports
```python
from dexscreener.exporters import dicts_to_csv
rows = [p.to_dict() for p in res.pairs]
print(dicts_to_csv(rows))
```

### Streaming
See README for a WebSocket example.
