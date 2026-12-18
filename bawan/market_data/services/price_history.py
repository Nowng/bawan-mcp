"""Price-history snapshot service (Phase 1b) — trading-day-aware cached history.

Faithful port of `maverick-mcp/maverick/market_data/service.py`'s history
layer (``MarketDataService`` history half only: constants, ``_trading_days``,
``_read_range``, ``_prepare_history``, ``_validate_history``,
``_commit_history``, ``get_price_history``). The quotes/fundamentals/overview/
cache-management parts stay in maverick; bawan's provider seam is the
``PriceHistoryAdapter``/`PriceHistorySource` protocol in
``bawan/technical/price_adapter.py`` (constructor-injected, no market_data
dependency on technical).

Corrections vs the maverick original (decided in planning):
* D3 window convention — maverick's Yahoo provider treats ``end`` as
  EXCLUSIVE (it fetches ``end + 1 day``); bawan's provider treats ``end`` as
  INCLUSIVE, so ``provider.get_price_history(symbol, start, end)`` receives
  the SAME window (no ``+timedelta(days=1)``).
* Lazy schema (integration decision, screening precedent
  ``bawan/screening/service.py:97-111``) — the constructor must not touch the
  database, so group wiring stays hermetic for registration/contract tests;
  the first ``get_price_history`` call ensures the schema under a lock.
* Calendar — no pandas_market_calendars / Yahoo exchange-suffix resolution;
  the default calendar is ``TWSETradingCalendar`` built lazily once per
  service instance (keeps its per-year closure cache), fed by the injected
  client (or ``TWSEAPIClient.get_instance()``).
"""

import asyncio
import math
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pandas as pd
from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker

from bawan.market_data.price_history_store import (
    commit_history_snapshot,
    lock_history_state,
    read_price_range,
    reserve_history_generation,
)
from bawan.market_data.trading_calendar import (
    MARKET_TIMEZONE,
    TWSETradingCalendar,
    _to_plain_date,
    _trading_days,
)
from bawan.market_data.types import PRICE_COLUMNS, HistoryRefresh
from bawan.market_data.universe import METADATA
from bawan.platform.db import (
    ensure_schema,
    read_only_session_scope,
    session_scope,
)

_DEFAULT_HISTORY_LOOKBACK_DAYS = 365
_HISTORY_REFRESH_INTERVAL = timedelta(hours=24)


class PriceHistoryService:
    """Owns the ``md_stocks``/``md_price_bars`` schema and the trading-day-aware
    price-history cache.

    Reserves a generation before provider I/O, then commits only a complete
    response that has not been superseded. Failures leave the prior bars and
    freshness intact. A current market-date bar stays provisional until a
    later date's refresh, conservatively including after hours.
    """

    def __init__(
        self,
        engine: Engine,
        provider: Any,
        client: Any = None,
        calendar: Any = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        self._engine = engine
        self._provider = provider
        self._client = client
        self._calendar = calendar
        self._default_calendar: Any = None
        self._clock = clock or (lambda: datetime.now(UTC))
        self._session_factory = sessionmaker(bind=engine)
        # Lazy schema (screening precedent, bawan/screening/service.py:97-111):
        # construction must not touch the database, so registration-time
        # wiring stays hermetic for contract tests.
        self._schema_ready = False
        self._schema_lock = asyncio.Lock()

    async def _ensure_schema(self) -> None:
        if self._schema_ready:
            return
        async with self._schema_lock:
            if self._schema_ready:
                return
            await asyncio.to_thread(ensure_schema, self._engine, METADATA)
            self._schema_ready = True

    def _resolve_calendar(self) -> Any:
        """Injected calendar wins; otherwise build ``TWSETradingCalendar`` lazily,
        once per service instance, so its per-year closure cache persists."""
        if self._calendar is not None:
            return self._calendar
        if self._default_calendar is None:
            self._default_calendar = TWSETradingCalendar(self._client)
        return self._default_calendar

    def _read_range(self, symbol: str, start: date, end: date) -> pd.DataFrame:
        with read_only_session_scope(self._session_factory) as session:
            return read_price_range(session, symbol, start, end)

    def _prepare_history(
        self, symbol: str, requested: list[date], now: datetime, today: date
    ) -> HistoryRefresh | None:
        with session_scope(self._session_factory, sqlite_immediate=True) as session:
            state = lock_history_state(session, symbol)
            stale = state.refreshed_at is None or not (
                timedelta(0) <= now - state.refreshed_at < _HISTORY_REFRESH_INTERVAL
            )
            missing = not set(requested) <= set(state.dates)
            current = today in requested or today in state.dates
            if not (stale or missing or current):
                return None
            generation = reserve_history_generation(session, state.stock_id)
            return HistoryRefresh(
                generation,
                min((requested[0], *state.dates)),
                max((requested[-1], *state.dates)),
                state.dates,
            )

    @staticmethod
    def _validate_history(
        symbol: str,
        frame: pd.DataFrame,
        refresh: HistoryRefresh,
        sessions: list[date],
        today: date,
    ) -> None:
        """Require all stored dates and the listed session suffix on one basis.

        Leading gaps can precede listing. Missing stored/interior/completed
        trailing sessions are partial responses; today's uncompleted bar may
        be absent, but an already stored current bar cannot disappear.
        """
        message = f"Incomplete price history refresh for {symbol}; cached snapshot preserved"
        if frame.empty or not set(PRICE_COLUMNS) <= set(frame.columns):
            raise ValueError(message)
        dates = [_to_plain_date(ts) for ts in frame.index]
        supplied = set(dates)
        first = min(dates)
        required = set(refresh.cached_dates) | {day for day in sessions if first <= day < today}
        if (
            len(supplied) != len(dates)
            or not required <= supplied
            or not supplied <= set(sessions) | set(refresh.cached_dates)
        ):
            raise ValueError(message)
        try:
            finite = all(
                math.isfinite(float(value)) for name in PRICE_COLUMNS for value in frame[name]
            )
        except (TypeError, ValueError):
            finite = False
        if not finite:
            raise ValueError(message)

    def _commit_history(
        self,
        symbol: str,
        refresh: HistoryRefresh,
        frame: pd.DataFrame,
        refreshed_at: datetime | None,
    ) -> bool:
        with session_scope(self._session_factory, sqlite_immediate=True) as session:
            return commit_history_snapshot(session, symbol, refresh.generation, frame, refreshed_at)

    async def get_price_history(
        self, symbol: str, start: date | None, end: date | None
    ) -> pd.DataFrame:
        """Refresh full adjusted snapshots on expansion, provisional bars, or 24h age.

        Reserve a generation before provider I/O, then commit only a complete
        response that has not been superseded. Failures leave the prior bars
        and freshness intact. A current market-date bar stays provisional
        until a later date's refresh, conservatively including after hours.
        """
        await self._ensure_schema()
        symbol = symbol.upper()
        now = self._clock().astimezone(UTC)
        calendar = self._resolve_calendar()
        today = now.astimezone(getattr(calendar, "tz", MARKET_TIMEZONE)).date()
        resolved_end = end or today
        resolved_start = start or (resolved_end - timedelta(days=_DEFAULT_HISTORY_LOOKBACK_DAYS))
        requested = (
            await asyncio.to_thread(
                _trading_days, resolved_start, min(resolved_end, today), calendar
            )
            if resolved_start <= min(resolved_end, today)
            else []
        )
        if requested:
            refresh = await asyncio.to_thread(self._prepare_history, symbol, requested, now, today)
            if refresh is not None:
                sessions = await asyncio.to_thread(
                    _trading_days, refresh.start, refresh.end, calendar
                )
                frame = await self._provider.get_price_history(symbol, refresh.start, refresh.end)
                if frame.empty and not refresh.cached_dates:
                    # An entirely pre-listing range can legitimately be empty.
                    # Leave freshness unset so later requests can retry.
                    return await asyncio.to_thread(
                        self._read_range, symbol, resolved_start, resolved_end
                    )
                self._validate_history(symbol, frame, refresh, sessions, today)
                accepted = await asyncio.to_thread(
                    self._commit_history,
                    symbol,
                    refresh,
                    frame,
                    None if today in sessions else now,
                )
                if not accepted:
                    raise ValueError("Price history refresh superseded by a newer request; retry")
        return await asyncio.to_thread(self._read_range, symbol, resolved_start, resolved_end)
