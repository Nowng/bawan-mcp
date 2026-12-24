"""Custom open-criteria screening: the three-source wiring behind
``screening_run_custom`` (P2 roadmap Task 6).

Independence red lines (plan §Task 6): never touch ``screens.py``,
``ScreeningCriteria``/``ScreenName``, or the ``scr_results`` table, and do
not merge into ``value_tools`` (§E ruling). Source tags reuse
``registry.SOURCE_TAGS["bawan.screening"]`` = ``{twse, tpex}``.

Field values come from three sources, assembled per symbol:

1. technical (13 fields) -- always recomputed from the price history
   window via :mod:`bawan.technical.frame_indicators`. The plan preferred
   reading the latest ``scr_results`` snapshot first, but its indicator
   keys (``sma50``/``rsi14``/...) do not match the catalog field names
   (``sma_5``/``rsi_14``/...) and 8 of 13 catalog fields are missing from
   snapshots, so the snapshot path was dropped (decision recorded during
   Task 6 mining).
2. valuation (3 fields) -- :func:`bawan.market_data.services.market_snapshot.market_snapshot`
   (one batch call for the whole market).
3. chips (4 fields) -- :func:`bawan.sources.twse.t86.t86_flows` for the
   last 5 trading days, summed per institution class. t86 reports shares
   (股); the catalog unit is 張, so values are divided by 1000.

Failure policy: each source is best-effort. A source failure only sets
its fields to ``None`` and appends a Chinese ``data_note`` -- the screen
never fails as a whole. ``None`` values never satisfy a filter condition
(see :func:`bawan.screening.custom_catalog.evaluate_condition`).
"""

import asyncio
from collections.abc import Callable
from datetime import date, timedelta

import pandas as pd
from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker

from bawan.market_data.services.market_snapshot import market_snapshot
from bawan.market_data.universe import list_symbols
from bawan.platform.db import read_only_session_scope
from bawan.platform.telemetry import get_logger
from bawan.screening.config import ScreeningSettings, get_screening_settings
from bawan.screening.custom_catalog import (
    evaluate_condition,
    validate_condition_filter,
)
from bawan.sources.twse.t86 import t86_flows
from bawan.technical import frame_indicators

logger = get_logger(__name__)

_HISTORY_WINDOW_DAYS = 400
_HISTORY_CONCURRENCY = 4
_CHIP_DAYS = 5
# Walk back at most this many calendar days while hunting 5 non-empty
# t86 trading days (weekends/holidays return ``None`` or empty flows).
_CHIP_LOOKBACK_LIMIT = 14
_SHARES_PER_LOT = 1000.0


def _last_or_none(series: pd.Series) -> float | None:
    """Last value of ``series`` as float, or ``None`` when NaN/missing."""
    if series is None or len(series) == 0:
        return None
    value = series.iloc[-1]
    if value is None or pd.isna(value):
        return None
    return float(value)


def _momentum_pct(close: pd.Series, bars: int) -> float | None:
    """Percent change of the last close vs ``bars`` trading days earlier."""
    if len(close) <= bars:
        return None
    past = close.iloc[-1 - bars]
    now = close.iloc[-1]
    if pd.isna(past) or pd.isna(now) or past == 0:
        return None
    return (float(now) / float(past) - 1.0) * 100.0


def _technical_values(frame: pd.DataFrame | None) -> dict[str, float | None]:
    """The 13 technical catalog fields from one OHLCV frame.

    Missing/empty history yields all-``None`` (best effort, per-source
    note appended by the caller); warmup NaNs likewise surface as ``None``.
    """
    empty = {
        "close": None,
        "sma_5": None,
        "sma_10": None,
        "sma_20": None,
        "sma_60": None,
        "rsi_14": None,
        "macd": None,
        "macd_hist": None,
        "atr_14": None,
        "volume": None,
        "volume_ratio_5d": None,
        "mom_20d": None,
        "mom_60d": None,
    }
    if frame is None or len(frame) == 0:
        return empty
    close = frame["Close"].astype(float)
    volume = frame["Volume"].astype(float)

    macd_frame = frame_indicators.macd(close)
    avg_volume_5d = volume.tail(5).mean()
    last_volume = volume.iloc[-1]
    volume_ratio = (
        float(last_volume) / float(avg_volume_5d)
        if not pd.isna(avg_volume_5d) and avg_volume_5d > 0
        else None
    )
    return {
        "close": _last_or_none(close),
        "sma_5": _last_or_none(frame_indicators.sma(close, 5)),
        "sma_10": _last_or_none(frame_indicators.sma(close, 10)),
        "sma_20": _last_or_none(frame_indicators.sma(close, 20)),
        "sma_60": _last_or_none(frame_indicators.sma(close, 60)),
        "rsi_14": _last_or_none(frame_indicators.rsi(close)),
        "macd": _last_or_none(macd_frame["macd"]),
        "macd_hist": _last_or_none(macd_frame["histogram"]),
        "atr_14": _last_or_none(
            frame_indicators.atr(
                frame["High"].astype(float),
                frame["Low"].astype(float),
                close,
            )
        ),
        "volume": _last_or_none(volume),
        "volume_ratio_5d": volume_ratio,
        "mom_20d": _momentum_pct(close, 20),
        "mom_60d": _momentum_pct(close, 60),
    }


def _chip_values(flow_days: list) -> dict[str, dict[str, float | None]]:
    """Accumulate per-code chip fields from 5 trading days of t86 flows.

    Shares are converted to 張 (÷1000). Codes without any flow day simply
    stay absent, and the caller renders them as ``None``.
    """
    totals: dict[str, dict[str, float]] = {}
    for flow_day in flow_days:
        for flow in flow_day.flows:
            acc = totals.setdefault(
                flow.code,
                {"foreign": 0.0, "trust": 0.0, "dealer": 0.0, "inst": 0.0},
            )
            acc["foreign"] += flow.net("foreign")
            acc["trust"] += flow.net("trust")
            acc["dealer"] += flow.net("dealer")
            acc["inst"] += flow.net("other")
    result: dict[str, dict[str, float | None]] = {}
    for code, acc in totals.items():
        result[code] = {
            "foreign_net_5d": acc["foreign"] / _SHARES_PER_LOT,
            "trust_net_5d": acc["trust"] / _SHARES_PER_LOT,
            "dealer_net_5d": acc["dealer"] / _SHARES_PER_LOT,
            "inst_net_5d": acc["inst"] / _SHARES_PER_LOT,
        }
    return result


class CustomScreenService:
    """Open-criteria screening over the 20-field catalog (Task 6)."""

    def __init__(
        self,
        client,
        market_data,
        settings: ScreeningSettings | None = None,
        universe_fn: Callable[[], list[str]] | None = None,
        engine: Engine | None = None,
    ) -> None:
        self._client = client
        self._market_data = market_data
        self._settings = settings or get_screening_settings()
        self._engine = engine
        self._universe_fn = universe_fn or self._default_universe

    def _default_universe(self) -> list[str]:
        if self._engine is None:
            raise RuntimeError("CustomScreenService: 需要 engine 或 universe_fn")
        session_factory = sessionmaker(bind=self._engine)
        with read_only_session_scope(session_factory) as session:
            return list_symbols(session)

    async def run_custom_screen(
        self, filter_json: dict, symbols: list[str] | None = None
    ) -> dict:
        """Evaluate ``filter_json`` against every universe symbol.

        Returns ``{"status", "filter_normalized", "universe_size",
        "matched", "results", "truncated", "data_notes"}``. Raises
        ``ValueError`` for an invalid filter (the tool shell converts it
        into a Chinese error dict).
        """
        normalized = validate_condition_filter(filter_json)
        data_notes: list[str] = []

        universe = list(symbols) if symbols else self._universe_fn()
        truncated = len(universe) > self._settings.universe_max
        if truncated:
            universe = universe[: self._settings.universe_max]
            data_notes.append(
                f"股票池超過上限 {self._settings.universe_max} 檔，已截斷，僅評選前 {len(universe)} 檔"
            )

        valuation, chips = await self._collect_sources(data_notes)
        technical = await self._collect_technical(universe, data_notes)

        group, conditions = next(iter(normalized.items()))
        results = []
        for symbol in universe:
            snap = valuation.get(symbol)
            chip = chips.get(symbol)
            values = {
                **technical.get(symbol, {}),
                "per": getattr(snap, "pe", None),
                "pbr": getattr(snap, "pb", None),
                "dividend_yield": getattr(snap, "dividend_yield", None),
                "foreign_net_5d": (chip or {}).get("foreign_net_5d"),
                "trust_net_5d": (chip or {}).get("trust_net_5d"),
                "dealer_net_5d": (chip or {}).get("dealer_net_5d"),
                "inst_net_5d": (chip or {}).get("inst_net_5d"),
            }
            outcomes = [evaluate_condition(cond, values) for cond in conditions]
            matched = all(outcomes) if group == "all" else any(outcomes)
            if matched:
                results.append(
                    {
                        "symbol": symbol,
                        "name": getattr(snap, "name", "") or "",
                        "values": values,
                    }
                )

        return {
            "status": "success",
            "filter_normalized": normalized,
            "universe_size": len(universe),
            "matched": len(results),
            "results": results,
            "truncated": truncated,
            "data_notes": data_notes,
        }

    async def _collect_technical(
        self, universe: list[str], data_notes: list[str]
    ) -> dict[str, dict[str, float | None]]:
        """Per-symbol price history → 13 technical fields (best effort)."""
        end = date.today()
        start = end - timedelta(days=_HISTORY_WINDOW_DAYS)
        semaphore = asyncio.Semaphore(_HISTORY_CONCURRENCY)
        failed: list[str] = []

        async def _fetch(symbol: str) -> tuple[str, dict[str, float | None]]:
            async with semaphore:
                try:
                    frame = await self._market_data.get_price_history(
                        symbol, start, end
                    )
                except Exception as exc:  # noqa: BLE001 -- best effort per symbol
                    logger.warning("custom screen: %s 价格历史读取失败: %s", symbol, exc)
                    failed.append(symbol)
                    return symbol, _technical_values(None)
                return symbol, _technical_values(frame)

        pairs = await asyncio.gather(*(_fetch(symbol) for symbol in universe))
        if failed:
            data_notes.append(
                f"技術面資料读取失敗 {len(failed)} 檔（{', '.join(failed)}），該些欄位回傳 None"
            )
        return dict(pairs)

    async def _collect_sources(
        self, data_notes: list[str]
    ) -> tuple[dict, dict[str, dict[str, float | None]]]:
        """Valuation snapshot + 5 trading days of t86 chip flows.

        Each source is wrapped independently: a failure only degrades its
        own fields to ``None`` plus a ``data_note``.
        """
        valuation: dict = {}
        try:
            valuation, _snapshot_days = await asyncio.to_thread(
                market_snapshot, self._client
            )
        except Exception as exc:  # noqa: BLE001 -- best effort per source
            logger.warning("custom screen: 估値來源失敗: %s", exc)
            data_notes.append(f"估値資料來源失敗（{exc}），pe/pbr/週息率欄位回傳 None")

        chips: dict[str, dict[str, float | None]] = {}
        try:
            flow_days = await self._fetch_chip_days()
            chips = _chip_values(flow_days)
        except Exception as exc:  # noqa: BLE001 -- best effort per source
            logger.warning("custom screen: 籌碼來源失敗: %s", exc)
            data_notes.append(f"籌碼資料來源失敗（{exc}），法人買賣超欄位回傳 None")
        return valuation, chips

    async def _fetch_chip_days(self) -> list:
        """Up to 5 non-empty t86 trading days, newest first, one call each."""
        flow_days = []
        day = date.today()
        for _ in range(_CHIP_LOOKBACK_LIMIT):
            if len(flow_days) >= _CHIP_DAYS:
                break
            flow_day = await asyncio.to_thread(
                t86_flows, self._client, "ALLBUT0999", day.strftime("%Y%m%d")
            )
            if flow_day is not None and flow_day.flows:
                flow_days.append(flow_day)
            day -= timedelta(days=1)
        return flow_days


_service: CustomScreenService | None = None


def configure(service: CustomScreenService) -> None:
    """Inject the service used by the module-level :func:`run_custom_screen`."""
    global _service
    _service = service


def _get_service() -> CustomScreenService:
    global _service
    if _service is None:
        from bawan.platform.api_client import TWSEAPIClient
        from bawan.platform.config import get_platform_settings
        from bawan.platform.db import create_engine_from_settings
        from bawan.technical.price_adapter import PriceHistoryAdapter

        client = TWSEAPIClient.get_instance()
        settings = get_platform_settings()
        _service = CustomScreenService(
            client=client,
            market_data=PriceHistoryAdapter(client),
            engine=create_engine_from_settings(settings.database),
        )
    return _service


async def run_custom_screen(
    filter_json: dict, symbols: list[str] | None = None
) -> dict:
    """Module-level entry the tool shell calls; see :meth:`CustomScreenService.run_custom_screen`."""
    return await _get_service().run_custom_screen(filter_json, symbols)
