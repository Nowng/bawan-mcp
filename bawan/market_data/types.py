"""Market data payload types. Bottom layer: imports nothing from this domain.

Ports `maverick/market_data/types.py` :26-32/:69-99 verbatim -- exactly the five
classes the portfolio seam consumes (P3b R1/R3 prerequisite — no dedicated spec
node; motivated by bawan.portfolio.service / bawan.platform.server-assembly).
Import adaptations per `bawan/p3b-porting-contract.md` §1; all other lines identical.

Phase 1b adds the price-history snapshot types (`PRICE_COLUMNS`, `HistoryState`,
`HistoryRefresh`) ported from `maverick/market_data/types.py` :12-32 -- consumed
by `bawan/market_data/price_history_store.py` and the price-history service.
"""

from dataclasses import dataclass
from datetime import date, datetime

from pydantic import BaseModel

PRICE_COLUMNS = ("Open", "High", "Low", "Close", "Volume")


@dataclass(frozen=True)
class HistoryState:
    stock_id: int
    refreshed_at: datetime | None
    dates: tuple[date, ...]


@dataclass(frozen=True)
class HistoryRefresh:
    generation: int
    start: date
    end: date
    cached_dates: tuple[date, ...]


class Quote(BaseModel):
    symbol: str
    price: float
    change: float
    change_percent: float
    volume: int
    timestamp: str


class CompanyInfo(BaseModel):
    name: str | None
    sector: str | None
    industry: str | None
    website: str | None
    description: str | None


class MarketNumbers(BaseModel):
    current_price: float | None
    market_cap: float | None
    enterprise_value: float | None
    shares_outstanding: float | None
    float_shares: float | None


class TradingStats(BaseModel):
    avg_volume: float | None
    avg_volume_10d: float | None
    beta: float | None
    week_52_high: float | None
    week_52_low: float | None


class Fundamentals(BaseModel):
    symbol: str
    company: CompanyInfo
    market_data: MarketNumbers
    valuation: dict[str, float | None]
    financials: dict[str, float | None]
    trading: TradingStats
