"""TWSE-backed market-data seam for the portfolio domain (P3b R3 glue, contract §1C).

This is glue code, not a verbatim port: no spec node cites it (contract §1C/§6).
"""

import asyncio
from datetime import date, timedelta
from typing import TYPE_CHECKING, Protocol

import pandas as pd

from bawan.market_data.services.market_snapshot import industry_of
from bawan.market_data.services.price_series import (
    adjust_bars,
    fetch_daily_bars,
    fetch_exright_events,
    months_back,
)
from bawan.market_data.types import (
    CompanyInfo,
    Fundamentals,
    MarketNumbers,
    Quote,
    TradingStats,
)
from bawan.platform.date_helper import taipei_today
from bawan.sources.mis.stock_info import realtime_quotes

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient

_DEFAULT_HISTORY_LOOKBACK_DAYS = 365
_VOLUME_LOTS_TO_SHARES = 1000


class PortfolioMarketDataSource(Protocol):
    """The market-data seam the portfolio services consume (contract §1C).

    Three methods, five consumed fields: ``get_quote(ticker)`` -> ``quote.price``;
    ``get_price_history(ticker, start, end)`` -> frame with ``Open/High/Low/Close/
    Volume`` columns, ``DatetimeIndex``, ascending most-recent-last;
    ``get_fundamentals(ticker)`` -> ``fundamentals.company.sector``.
    """

    async def get_quote(self, symbol: str) -> Quote: ...

    async def get_price_history(
        self, symbol: str, start: date, end: date | None
    ) -> pd.DataFrame: ...

    async def get_fundamentals(self, symbol: str) -> Fundamentals: ...


class PortfolioMarketData:
    """TWSE-backed seam: implements PortfolioMarketDataSource over TWSEAPIClient."""

    def __init__(self, client: "TWSEAPIClient") -> None:
        self._client = client

    async def get_quote(self, symbol: str) -> Quote:
        """MIS realtime quote first (``z``=price, ``y``=prev_close, ``v``=volume in
        張 -> shares); falls back to the latest ``Bar.close`` from ``fetch_daily_bars``
        (``change=0.0``); raises when both fail -- the reference services catch and
        drop the symbol, never crash the dashboard.
        """
        try:
            quotes = await asyncio.to_thread(realtime_quotes, self._client, [symbol])
        except Exception:
            quotes = []
        raw = quotes[0] if quotes else None
        if raw is not None and raw.price is not None:
            price = float(raw.price)
            prev_close = float(raw.prev_close) if raw.prev_close is not None else None
            change = price - prev_close if prev_close is not None else 0.0
            change_percent = (change / prev_close) * 100.0 if prev_close else 0.0
            return Quote(
                symbol=symbol,
                price=price,
                change=change,
                change_percent=change_percent,
                volume=int(raw.volume or 0) * _VOLUME_LOTS_TO_SHARES,
                timestamp=f"{raw.date} {raw.time}",
            )

        market, _name, bars = await asyncio.to_thread(
            fetch_daily_bars, self._client, symbol, months_back(1)
        )
        latest = bars[-1] if market is not None and bars else None
        if latest is None or latest.close is None:
            raise RuntimeError(f"portfolio seam: no quote available for {symbol!r}")
        return Quote(
            symbol=symbol,
            price=float(latest.close),
            change=0.0,
            change_percent=0.0,
            volume=int(latest.volume),
            timestamp=latest.day.isoformat(),
        )

    async def get_price_history(self, symbol: str, start: date, end: date | None) -> pd.DataFrame:
        """Backward-adjusted daily bars over ``[start, end]`` -- mirrors
        ``bawan/technical/price_adapter.py``'s ``PriceHistoryAdapter.get_price_history``
        (contract §1C): ``end=None`` resolves to Taipei today, ``start=None`` to
        end - 365 days; frame columns ``Open/High/Low/Close/Volume`` with a
        ``DatetimeIndex``, ascending most-recent-last; empty frame when the code
        trades on neither market.
        """
        resolved_end = end if end is not None else taipei_today().date()
        resolved_start = start if start is not None else resolved_end - timedelta(days=365)
        span_months = (resolved_end - resolved_start).days // 30 + 2
        months = months_back(span_months, resolved_end)
        market, _name, bars = await asyncio.to_thread(
            fetch_daily_bars, self._client, symbol, months
        )
        if market is None or not bars:
            return _frame_from_bars([])
        events = await asyncio.to_thread(
            fetch_exright_events,
            self._client,
            market,
            symbol,
            resolved_start,
            resolved_end,
        )
        adjusted = await asyncio.to_thread(adjust_bars, bars, events)
        rows = [bar for bar in adjusted if resolved_start <= bar.day <= resolved_end]
        return _frame_from_bars(rows)

    async def get_fundamentals(self, symbol: str) -> Fundamentals:
        """``fundamentals.company.sector`` via ``industry_of`` (the two-digit 產業別
        code -- the only field the portfolio domain consumes); every other field
        ``None``/empty (contract §1C)."""
        sector = await asyncio.to_thread(industry_of, self._client, symbol)
        return Fundamentals(
            symbol=symbol,
            company=CompanyInfo(
                name=None,
                sector=sector,
                industry=None,
                website=None,
                description=None,
            ),
            market_data=MarketNumbers(
                current_price=None,
                market_cap=None,
                enterprise_value=None,
                shares_outstanding=None,
                float_shares=None,
            ),
            valuation={},
            financials={},
            trading=TradingStats(
                avg_volume=None,
                avg_volume_10d=None,
                beta=None,
                week_52_high=None,
                week_52_low=None,
            ),
        )


def _frame_from_bars(bars: list) -> pd.DataFrame:
    """One row per trading day: ``Open/High/Low/Close/Volume`` columns with a
    ``DatetimeIndex`` from bar dates (contract §1C frame contract). Same shape as
    ``bawan/technical/price_adapter.py``'s private builder -- inlined here because
    the contract forbids private cross-domain imports."""
    return pd.DataFrame(
        {
            "Open": [bar.open for bar in bars],
            "High": [bar.high for bar in bars],
            "Low": [bar.low for bar in bars],
            "Close": [bar.close for bar in bars],
            "Volume": [bar.volume for bar in bars],
        },
        index=pd.DatetimeIndex([bar.day for bar in bars]),
    )
