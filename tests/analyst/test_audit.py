"""Tests for bawan.analyst.audit — watchlist coverage audit (fake fetcher, no network)."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, insert
from sqlalchemy.orm import sessionmaker

from bawan.analyst.audit import (
    AuditRow,
    audit_symbols,
    collect_watchlist_symbols,
    format_audit_report,
)
from bawan.platform.db import ensure_schema
from bawan.portfolio.watchlist import METADATA, WATCHLIST_ITEMS, WATCHLISTS
from bawan.sources.yahoo_analyst import AnalystConsensus, EpsEstimate, RatingDistribution


def _consensus(symbol: str = "2330.TW", count: int = 35) -> AnalystConsensus:
    return AnalystConsensus(
        symbol=symbol,
        currency="TWD",
        analyst_count=count,
        recommendation_key="buy",
        recommendation_mean=Decimal("1.31"),
        target_mean=Decimal("3422.71"),
        target_median=Decimal("3358.00"),
        target_high=Decimal("5000.00"),
        target_low=Decimal("2700.00"),
        current_price=Decimal("2120.00"),
        distribution=RatingDistribution(strong_buy=9, buy=26, hold=1, sell=0, strong_sell=0),
        eps_estimates=(
            EpsEstimate(
                period="0q", avg=Decimal("33.14"), low=None, high=None, number_of_analysts=21
            ),
            EpsEstimate(
                period="0y", avg=Decimal("120.50"), low=None, high=None, number_of_analysts=18
            ),
            EpsEstimate(
                period="+1y", avg=Decimal("135.00"), low=None, high=None, number_of_analysts=15
            ),
        ),
    )


def test_hit_thin_miss_classification():
    fetcher_map = {
        "2330": _consensus("2330.TW", 35),
        "3529": _consensus("3529.TWO", 2),
        "9999": None,
    }
    rows = audit_symbols(["2330", "3529", "9999"], lambda s: fetcher_map[s])
    by_symbol = {r.symbol: r for r in rows}
    assert by_symbol["2330"].status == "hit"
    assert by_symbol["2330"].resolved == "2330.TW"
    assert by_symbol["2330"].analyst_count == 35
    assert by_symbol["2330"].eps_0y == Decimal("120.50")
    assert by_symbol["2330"].eps_plus_1y == Decimal("135.00")
    assert by_symbol["3529"].status == "thin"
    assert by_symbol["9999"].status == "miss"
    assert by_symbol["9999"].resolved is None
    assert "查無" in by_symbol["9999"].note


def test_fetcher_exception_becomes_miss():
    def boom(symbol: str):
        raise RuntimeError("上游擷取失败")

    rows = audit_symbols(["0050"], boom)
    assert rows[0].status == "miss"
    assert rows[0].resolved is None
    assert "查詢失敗" in rows[0].note


def test_thin_threshold_injectable():
    fetcher = lambda s: _consensus("3529.TWO", 2)  # noqa: E731
    rows = audit_symbols(["3529"], fetcher, thin_threshold=1)
    assert rows[0].status == "hit"


def test_format_audit_report_summary():
    fetcher_map = {
        "2330": _consensus("2330.TW", 35),
        "3529": _consensus("3529.TWO", 2),
        "9999": None,
    }
    rows = audit_symbols(list(fetcher_map), lambda s: fetcher_map[s])
    report = format_audit_report(rows)
    assert "hit" in report and "thin" in report and "miss" in report
    assert "1" in report  # hit 家數
    assert "覆蓋率" in report
    assert "66.7" in report  # (1 hit + 1 thin) / 3


def _engine_with_watchlists():
    engine = create_engine("sqlite://")
    ensure_schema(engine, METADATA)
    factory = sessionmaker(bind=engine)
    with factory() as session:
        with session.begin():
            result = session.execute(insert(WATCHLISTS).values(name="核心持股", description=None))
            wl_id = result.inserted_primary_key[0]
            session.execute(
                insert(WATCHLIST_ITEMS).values(
                    [
                        {"watchlist_id": wl_id, "symbol": "2330", "added_at": datetime(2026, 1, 1)},
                        {"watchlist_id": wl_id, "symbol": "3529", "added_at": datetime(2026, 1, 2)},
                        {"watchlist_id": wl_id, "symbol": "2330", "added_at": datetime(2026, 1, 3)},
                    ]
                )
            )
    return engine


def test_collect_watchlist_symbols_sorted_dedup():
    engine = _engine_with_watchlists()
    assert collect_watchlist_symbols(engine, "核心持股") == ["2330", "3529"]


def test_collect_watchlist_symbols_missing_raises_chinese():
    engine = _engine_with_watchlists()
    with pytest.raises(ValueError, match="尚未建立"):
        collect_watchlist_symbols(engine, "沒有這個")


def test_collect_watchlist_symbols_missing_table_raises_chinese():
    engine = create_engine("sqlite://")  # no tables at all
    with pytest.raises(ValueError, match="尚未建立"):
        collect_watchlist_symbols(engine, "核心持股")


def test_audit_row_is_frozen():
    row = AuditRow(
        symbol="2330",
        resolved="2330.TW",
        status="hit",
        analyst_count=35,
        eps_0y=Decimal("1"),
        eps_plus_1y=Decimal("2"),
        target_mean=Decimal("3"),
        recommendation_key="buy",
        note="",
    )
    with pytest.raises(FrozenInstanceError):
        row.status = "miss"  # type: ignore[misc]
