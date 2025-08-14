from __future__ import annotations
from dataclasses import dataclass
from typing import Dict

@dataclass
class Metrics:
    request_count: int = 0
    error_count: int = 0
    cache_hits: int = 0
    total_latency_ms: float = 0.0
    def record_request(self) -> None: self.request_count += 1
    def record_error(self) -> None: self.error_count += 1
    def record_cache_hit(self) -> None: self.cache_hits += 1
    def record_latency(self, ms: float) -> None: self.total_latency_ms += ms
    def snapshot(self) -> Dict[str, float]:
        avg = (self.total_latency_ms / self.request_count) if self.request_count else 0.0
        return {"request_count": float(self.request_count), "error_count": float(self.error_count),
                "cache_hits": float(self.cache_hits), "avg_latency_ms": float(avg)}
