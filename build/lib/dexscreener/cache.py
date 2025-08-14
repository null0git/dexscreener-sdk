from __future__ import annotations
from typing import Any, Optional, Tuple
from cachetools import TTLCache

class EndpointCache:
    def __init__(self, maxsize: int = 1024, ttl: int = 10) -> None:
        self.cache: TTLCache[Tuple[str, str], Any] = TTLCache(maxsize=maxsize, ttl=ttl)
    def get(self, key: Tuple[str, str]) -> Optional[Any]:
        return self.cache.get(key)
    def set(self, key: Tuple[str, str], value: Any) -> None:
        self.cache[key] = value
