from __future__ import annotations
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class TokenRef(BaseModel):
    address: str = Field(..., description="Token address")
    name: Optional[str] = None
    symbol: Optional[str] = None

class TxnWindow(BaseModel):
    buys: int = 0
    sells: int = 0

class Txns(BaseModel):
    m5: TxnWindow
    h1: TxnWindow
    h6: TxnWindow
    h24: TxnWindow

class Volume(BaseModel):
    m5: float = 0.0
    h1: float = 0.0
    h6: float = 0.0
    h24: float = 0.0

class PriceChange(BaseModel):
    m5: float = 0.0
    h1: float = 0.0
    h6: float = 0.0
    h24: float = 0.0

class Liquidity(BaseModel):
    usd: Optional[float] = None
    base: Optional[float] = None
    quote: Optional[float] = None

class Socials(BaseModel):
    twitter: Optional[str] = None
    telegram: Optional[str] = None
    discord: Optional[str] = None
    website: Optional[str] = None
    def as_dict(self) -> Dict[str, Optional[str]]:
        return self.model_dump()

class Metrics(BaseModel):
    price_usd: Optional[float] = None
    liquidity_usd: Optional[float] = None
    volume_24h: Optional[float] = None

class PrintableMixin:
    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()
    def get(self, field: str, default: Any = None) -> Any:
        return self.to_dict().get(field, default)

class Pair(PrintableMixin, BaseModel):
    chainId: str
    dexId: Optional[str] = None
    url: Optional[str] = None
    pairAddress: str
    baseToken: TokenRef
    quoteToken: TokenRef
    priceNative: Optional[str] = None
    priceUsd: Optional[str] = None
    txns: Optional[Txns] = None
    volume: Optional[Volume] = None
    priceChange: Optional[PriceChange] = None
    liquidity: Optional[Liquidity] = None
    fdv: Optional[float] = None
    pairCreatedAt: Optional[int] = None
    socials: Optional[Socials] = None
    metrics: Optional[Metrics] = None

    def social_links(self) -> Dict[str, Optional[str]]:
        return self.socials.as_dict() if self.socials else {}

    def market_summary(self) -> Dict[str, Any]:
        return {
            "price_usd": self.metrics.price_usd if self.metrics else self.priceUsd,
            "liquidity_usd": self.liquidity.usd if self.liquidity and self.liquidity.usd is not None else None,
            "fdv": self.fdv,
            "volume_24h": self.volume.h24 if self.volume and self.volume.h24 is not None else None,
        }

    def __str__(self) -> str:
        base = f"[Pair] {self.baseToken.symbol}/{self.quoteToken.symbol} ({self.chainId})"
        price = self.priceUsd or self.priceNative or "?"
        liq = self.liquidity.usd if self.liquidity and self.liquidity.usd is not None else "?"
        vol = self.volume.h24 if self.volume and self.volume.h24 is not None else "?"
        lines = [base, f"Price: {price} | 24h Vol: {vol} | Liquidity: {liq}"]
        if self.socials and (self.socials.twitter or self.socials.website):
            if self.socials.twitter: lines.append(f"Twitter: {self.socials.twitter}")
            if self.socials.website: lines.append(f"Website: {self.socials.website}")
        return "\n".join(lines)

class PairsResponse(BaseModel):
    schemaVersion: Optional[str] = None
    pairs: List[Pair] = []

class TokenProfile(BaseModel):
    address: str
    description: Optional[str] = None
    links: Optional[Dict[str, str]] = None
    icon: Optional[str] = None

class TokenProfilesResponse(BaseModel):
    schemaVersion: Optional[str] = None
    items: List[TokenProfile] = []

class BoostItem(BaseModel):
    address: str
    amount: Optional[float] = None
    chainId: Optional[str] = None

class BoostsResponse(BaseModel):
    schemaVersion: Optional[str] = None
    items: List[BoostItem] = []
