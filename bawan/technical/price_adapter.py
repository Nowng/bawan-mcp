"""Price-history source for the technical domain (P2d Task B glue, contract §3).

This is glue code, not a verbatim port: no spec node cites it (contract §3/§6).
It exists because maverick's ``TechnicalService`` consumes a price-history
source with the single method ``get_price_history(symbol, start, end) ->
pandas.DataFrame`` (adjusted OHLCV bars, ``DatetimeIndex``, one row per
trading day), while bawan's full ``MarketDataService`` is P3a scope.
``PriceHistorySource`` is the Protocol that seam; ``PriceHistoryAdapter``
implements it over the already-ported ``bawan.market_data.services.price_series``
layer (TWSE/TPEx sync HTTP). P3a may replace the adapter with the real
``MarketDataService`` behind the same Protocol — that is the point of the
Protocol.

Adjusted-price equivalence caveat (impl-map Risks #2, documented not blocking):
the maverick reference stack fetched yfinance auto-adjusted US-style bars;
this adapter uses TWSE 還原權息 (backward-adjusted) bars via
``fetch_exright_events`` + ``adjust_bars``. Same semantics (every price
before an ex-date multiplied by the event factor ``reference / close_before``),
different data source, per the domain design.

Symbols are TW-only 4-digit TWSE/OTC codes; the market (上市/上櫃) is
detected from ``fetch_daily_bars``' return, not passed in.
"""

import asyncio
from datetime import date
from typing import TYPE_CHECKING, Protocol

import pandas as pd

from ..market_data.services.price_series import (
    adjust_bars,
    fetch_daily_bars,
    fetch_exright_events,
    months_back,
)

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient


class PriceHistorySource(Protocol):
    """The price-history seam ``TechnicalService`` consumes (contract §3).

    Contract §3 binds the exact surface: one async method, adjusted price
    history for ``symbol`` over ``[start, end]`` as a pandas DataFrame.
    """

    async def get_price_history(self, symbol: str, start: date, end: date) -> pd.DataFrame:
        """Adjusted OHLCV bars for ``symbol`` in ``[start, end]`` (contract §3)."""
        ...


class PriceHistoryAdapter:
    """``PriceHistorySource`` over the bawan market-data price-series layer.

    Contract §3: bridges ``bawan/market_data/services/price_series.py``
    (``fetch_daily_bars`` → ``fetch_exright_events`` → ``adjust_bars``, all
    sync HTTP wrapped in ``asyncio.to_thread``) so that
    ``TechnicalService(market_data=...)`` works today. TW-only 4-digit
    symbols; market (TWSE 上市 / OTC 上櫃) detected from the
    ``fetch_daily_bars`` return. See the module docstring for the
    yfinance→TWSE adjusted-price equivalence caveat (impl-map Risks #2).
    """

    def __init__(self, client: "TWSEAPIClient") -> None:
        """Bind the adapter to a ``TWSEAPIClient`` (contract §3: the adapter
        bridges the ported market-data layer, which is client-driven; callers
        typically pass ``TWSEAPIClient.get_instance()``, api_client.py:120)."""
        self._client = client

    async def get_price_history(self, symbol: str, start: date, end: date) -> pd.DataFrame:
        """Fetch backward-adjusted daily bars for ``symbol`` in ``[start, end]``.

        Implements contract §3 exactly:

        - month span derived from ``(end - start).days`` (30-day months plus
          one edge month, which provably covers every calendar month
          overlapping ``[start, end]``);
        - ``fetch_daily_bars(client, code, months)`` per the month list, then
          ``fetch_exright_events`` + ``adjust_bars`` — all three sync HTTP
          functions via ``asyncio.to_thread`` (contract §3);
        - bars filtered to ``[start, end]``;
        - frame columns ``Open/High/Low/Close/Volume`` with a
          ``DatetimeIndex`` from bar dates, one row per trading day;
        - empty frame when no bars (also when the code trades on neither
          market, i.e. ``fetch_daily_bars`` returns ``market=None``).
        """
        span_months = (end - start).days // 30 + 2
        months = months_back(span_months, end)
        market, _name, bars = await asyncio.to_thread(
            fetch_daily_bars, self._client, symbol, months
        )
        if market is None or not bars:
            return _empty_frame()
        events = await asyncio.to_thread(
            fetch_exright_events, self._client, market, symbol, start, end
        )
        adjusted = await asyncio.to_thread(adjust_bars, bars, events)
        rows = [bar for bar in adjusted if start <= bar.day <= end]
        return _frame_from_bars(rows)


def _frame_from_bars(bars: list) -> pd.DataFrame:
    """One row per trading day: ``Open/High/Low/Close/Volume`` columns with a
    ``DatetimeIndex`` from bar dates (contract §3 frame contract)."""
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


def _empty_frame() -> pd.DataFrame:
    """The contract §3 "empty frame when no bars" case: same columns and
    index type, zero rows."""
    return _frame_from_bars([])
