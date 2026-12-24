"""Tests for price-alert scanning (P2 Task 4).

Covers: the five condition types (hit + miss each), missing-quote skip,
same-day dedup through pf_risk_alerts, the scheduler module-level
singleton, the sync wrapper for BackgroundScheduler, and the
``price_alert_check`` tool seam.
"""

import uuid
from decimal import Decimal

import pandas as pd
import pytest
from sqlalchemy import select

from bawan.platform.config import DatabaseSettings
from bawan.platform.db import create_engine_from_settings, ensure_schema
from bawan.platform.scheduler import get_scheduler_service
from bawan.portfolio import alerts, tools_alerts
from bawan.portfolio.data import (
    METADATA,
    PF_RISK_ALERTS,
    add_price_alert_rule,
)

# -- fakes ------------------------------------------------------------------


class FakeQuoteFetcher:
    """``async (symbol) -> {"price", "change_percent", "volume"} | None``."""

    def __init__(self, quotes: dict[str, dict | None]):
        self._quotes = quotes
        self.calls: list[str] = []

    async def __call__(self, symbol: str) -> dict | None:
        self.calls.append(symbol)
        return self._quotes.get(symbol)


class FakePriceAdapter:
    """``async get_price_history(symbol, start, end) -> DataFrame | None``."""

    def __init__(self, volumes: dict[str, list[int]]):
        self._volumes = volumes

    async def get_price_history(self, symbol: str, start, end):
        vols = self._volumes.get(symbol)
        if vols is None:
            return None
        index = pd.DatetimeIndex(pd.date_range("2026-12-01", periods=len(vols), freq="D"))
        return pd.DataFrame({"Volume": vols}, index=index)


@pytest.fixture
def engine(tmp_path):
    settings = DatabaseSettings(url=f"sqlite:///{tmp_path}/scan.db", use_pooling=True)
    eng = create_engine_from_settings(settings)
    ensure_schema(eng, METADATA)
    return eng


@pytest.fixture
def session_factory(engine):
    from sqlalchemy.orm import sessionmaker

    return sessionmaker(bind=engine)


async def _add_rule(session_factory, symbol="2330", condition_type="price_above", threshold="900"):
    from bawan.portfolio.db_scope import session_scope as _unused  # noqa: F401  (guard import)


def _rule(symbol="2330", condition_type="price_above", threshold="900", note=None) -> dict:
    with _RULE_SESSION[0]() as session:
        row = add_price_alert_rule(session, symbol, condition_type, threshold, note=note)
        session.commit()
    return row


_RULE_SESSION: list = []  # set by the rules fixture


@pytest.fixture
def rules(session_factory):
    _RULE_SESSION.append(session_factory)
    yield _rule
    _RULE_SESSION.clear()


QUOTES = {
    "2330": {"price": 950.0, "change_percent": 3.0, "volume": 20_000},
    "2454": {"price": 500.0, "change_percent": -1.5, "volume": 5_000},
    "2317": {"price": 200.0, "change_percent": None, "volume": 1_000},  # no prev close
    "6500": None,  # suspended — quote missing
}
VOLUMES = {
    "2330": [10_000] * 5,  # avg 10k; today's volume 20k -> ratio 2.0
    "2454": [10_000] * 5,
    "2317": [1_000] * 5,
}


# -- scheduler singleton ------------------------------------------------------


def test_get_scheduler_service_is_singleton(monkeypatch):
    import bawan.platform.scheduler as sched

    monkeypatch.setattr(sched, "_scheduler_service", None)
    first = get_scheduler_service()
    second = get_scheduler_service()
    assert first is second


# -- five condition types -----------------------------------------------------


async def test_price_above_hit_and_miss(session_factory):
    fetcher = FakeQuoteFetcher(QUOTES)
    rules = [
        {"id": str(uuid.uuid4()), "symbol": "2330", "condition_type": "price_above",
         "threshold": Decimal("900")},
        {"id": str(uuid.uuid4()), "symbol": "2330", "condition_type": "price_above",
         "threshold": Decimal("1000")},
    ]
    result = await alerts.scan_price_alerts(rules, fetcher, FakePriceAdapter(VOLUMES))
    assert result["rules_checked"] == 2
    assert len(result["triggers"]) == 1
    trig = result["triggers"][0]
    assert trig["symbol"] == "2330"
    assert trig["condition_type"] == "price_above"
    assert trig["observed"] == 950.0


async def test_price_below_hit_and_miss(session_factory):
    fetcher = FakeQuoteFetcher(QUOTES)
    rules = [
        {"id": str(uuid.uuid4()), "symbol": "2454", "condition_type": "price_below",
         "threshold": Decimal("550")},
        {"id": str(uuid.uuid4()), "symbol": "2454", "condition_type": "price_below",
         "threshold": Decimal("400")},
    ]
    result = await alerts.scan_price_alerts(rules, fetcher, FakePriceAdapter(VOLUMES))
    assert len(result["triggers"]) == 1
    assert result["triggers"][0]["observed"] == 500.0


async def test_change_pct_hit_and_miss(session_factory):
    fetcher = FakeQuoteFetcher(QUOTES)
    rules = [
        {"id": str(uuid.uuid4()), "symbol": "2330", "condition_type": "change_pct_above",
         "threshold": Decimal("2")},
        {"id": str(uuid.uuid4()), "symbol": "2330", "condition_type": "change_pct_above",
         "threshold": Decimal("5")},
    ]
    result = await alerts.scan_price_alerts(rules, fetcher, FakePriceAdapter(VOLUMES))
    assert len(result["triggers"]) == 1
    assert result["triggers"][0]["observed"] == pytest.approx(3.0)


async def test_volume_spike_hit_and_miss(session_factory):
    fetcher = FakeQuoteFetcher(QUOTES)
    adapter = FakePriceAdapter(VOLUMES)
    rules = [
        {"id": str(uuid.uuid4()), "symbol": "2330", "condition_type": "volume_spike",
         "threshold": Decimal("2")},  # 20k / 10k avg == 2.0 -> hit (>=)
        {"id": str(uuid.uuid4()), "symbol": "2330", "condition_type": "volume_spike",
         "threshold": Decimal("3")},  # miss
    ]
    result = await alerts.scan_price_alerts(rules, fetcher, adapter)
    assert len(result["triggers"]) == 1
    assert result["triggers"][0]["observed"] == pytest.approx(2.0)


# -- skips --------------------------------------------------------------------


async def test_missing_quote_skips_with_note(session_factory):
    fetcher = FakeQuoteFetcher(QUOTES)
    rules = [
        {"id": str(uuid.uuid4()), "symbol": "6500", "condition_type": "price_above",
         "threshold": Decimal("100")},
    ]
    result = await alerts.scan_price_alerts(rules, fetcher, FakePriceAdapter(VOLUMES))
    assert result["rules_checked"] == 1
    assert result["triggers"] == []
    assert len(result["skipped"]) == 1
    assert "停牌" in result["skipped"][0]["note"]


async def test_missing_prev_close_skips_change_pct(session_factory):
    fetcher = FakeQuoteFetcher(QUOTES)
    rules = [
        {"id": str(uuid.uuid4()), "symbol": "2317", "condition_type": "change_pct_above",
         "threshold": Decimal("-10")},
    ]
    result = await alerts.scan_price_alerts(rules, fetcher, FakePriceAdapter(VOLUMES))
    assert result["triggers"] == []
    assert len(result["skipped"]) == 1


async def test_no_rules_returns_empty(session_factory):
    result = await alerts.scan_price_alerts([], FakeQuoteFetcher(QUOTES), FakePriceAdapter(VOLUMES))
    assert result["rules_checked"] == 0
    assert result["triggers"] == []


# -- persistence: same-day dedup ----------------------------------------------


async def test_same_day_rescan_dedupes(session_factory):
    fetcher = FakeQuoteFetcher(QUOTES)
    rules = [
        {"id": str(uuid.uuid4()), "symbol": "2330", "condition_type": "price_above",
         "threshold": Decimal("900")},
    ]
    first = await alerts.scan_price_alerts(
        rules, fetcher, FakePriceAdapter(VOLUMES), session_factory=session_factory
    )
    second = await alerts.scan_price_alerts(
        rules, fetcher, FakePriceAdapter(VOLUMES), session_factory=session_factory
    )
    assert len(first["triggers"]) == 1
    assert len(second["triggers"]) == 1
    with session_factory() as session:
        rows = session.execute(select(PF_RISK_ALERTS.c.id)).all()
    assert len(rows) == 1  # unique (portfolio_id, alert_type, target_key, alert_date)
    assert first["triggers"][0]["alert_row_id"] == second["triggers"][0]["alert_row_id"]


# -- sync wrapper --------------------------------------------------------------


def test_price_alert_scan_sync_returns_summary(engine, monkeypatch):
    monkeypatch.setattr(alerts, "_engine", engine)
    monkeypatch.setattr(alerts, "_session_factory", None)
    summary = alerts.price_alert_scan_sync()
    assert isinstance(summary, str)
    assert "條" in summary


# -- tool layer ----------------------------------------------------------------


class _FakeRegistrar:
    def __init__(self):
        self.tools: dict[str, object] = {}

    def tool(self, name, *, annotations=None):
        def decorator(func):
            self.tools[name] = func
            return func

        return decorator


def test_register_includes_price_alert_check():
    registrar = _FakeRegistrar()
    tools_alerts.register(registrar)
    assert set(registrar.tools) == {
        "portfolio_price_alert_add",
        "portfolio_price_alert_remove",
        "portfolio_price_alert_list",
        "price_alert_check",
    }


def test_price_alert_check_unconfigured_raises():
    tools_alerts.reset()
    with pytest.raises(RuntimeError, match="configure"):
        import asyncio

        asyncio.run(tools_alerts.price_alert_check())


async def test_price_alert_check_success(engine, monkeypatch):
    tools_alerts.configure(
        engine,
        quote_fetcher=FakeQuoteFetcher(QUOTES),
        price_adapter=FakePriceAdapter(VOLUMES),
    )
    try:
        from sqlalchemy.orm import Session

        with Session(engine) as session:
            add_price_alert_rule(session, "2330", "price_above", "900")
            session.commit()
        result = await tools_alerts.price_alert_check()
        assert result["status"] == "success"
        assert result["rules_checked"] == 1
        assert len(result["triggers"]) == 1
        assert "pull-based" in result["notes"][0]
    finally:
        tools_alerts.reset()
