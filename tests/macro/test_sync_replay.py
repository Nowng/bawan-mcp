"""P3 gate: sync layer replay — fixtures through sync_payloads into SQLite,
plus sync_source lifecycle with a stubbed fetcher (offline)."""

from __future__ import annotations

from pathlib import Path

import pytest

from bawan.macro import db, sync

FIX = Path(__file__).parent / "fixtures"


def _text(name):
    return (FIX / name).read_text(encoding="utf-8")


@pytest.fixture
def conn():
    c = db.connect(":memory:")
    yield c
    c.close()


ALL = {
    "cbc": [("BP01D01", (_text("cbc_BP01D01"),)), ("EF03M01", (_text("cbc_EF03M01"),))],
    "securities": [("securities.csv", (_text("cbc_securities_csv"),))],
    "ndc": [("cycle.zip", ((FIX / "ndc_cycle_zip").read_bytes(),))],
    "mol": [("monthly.json", (_text("mol_monthly_json"),))],
    "bot": [("euro", (_text("bot_euro_json"),)), ("us", (_text("bot_us_json"),))],
    "customs": [("export.csv", (_text("customs_json"),))],
    "stocks": [("listed", (_text("listed_stock_json"),)), ("otc", (_text("otc_stock_json"),))],
}


def test_sync_payloads_all_sources(conn):
    total = 0
    for source, items in ALL.items():
        result = sync.sync_payloads(conn, source, [(k, p[0]) for k, p in items])
        assert result["errors"] == [], f"{source}: {result['errors']}"
        assert result["rows"] > 0, source
        total += result["rows"]
    assert total > 10_000

    # every source has raw_store rows and indicators
    for source in ALL:
        n_raw = conn.execute(
            "SELECT COUNT(*) FROM raw_store WHERE source = ?", (source,)
        ).fetchone()[0]
        n_ind = conn.execute(
            "SELECT COUNT(*) FROM indicator WHERE source = ?", (source,)
        ).fetchone()[0]
        assert n_raw >= 1 and n_ind >= 1, source

    # obs join integrity + FTS index populated
    orphans = conn.execute(
        "SELECT COUNT(*) FROM obs o LEFT JOIN indicator i ON o.indicator_id = i.id "
        "WHERE i.id IS NULL"
    ).fetchone()[0]
    assert orphans == 0
    hits = conn.execute(
        "SELECT COUNT(*) FROM indicator_fts WHERE indicator_fts MATCH '失業率'"
    ).fetchone()[0]
    assert hits >= 1

    # idempotent replay: same rows, no duplicates
    before = conn.execute("SELECT COUNT(*) FROM obs").fetchone()[0]
    for source, items in ALL.items():
        sync.sync_payloads(conn, source, [(k, p[0]) for k, p in items])
    after = conn.execute("SELECT COUNT(*) FROM obs").fetchone()[0]
    assert after == before


def test_sync_payloads_cbc_error_isolation(conn):
    result = sync.sync_payloads(conn, "cbc", [
        ("BAD01", "{not json"),
        ("EF03M01", _text("cbc_EF03M01")),
    ])
    assert len(result["errors"]) == 1
    assert result["errors"][0]["key"] == "BAD01"
    assert result["rows"] > 0  # good dataset still stored


def test_sync_source_statuses(conn, monkeypatch):
    monkeypatch.setattr(
        sync, "fetch_source",
        lambda s: [(k, p[0]) for k, p in ALL["mol"]] if s == "mol" else (_ for _ in ()).throw(RuntimeError("boom")),
    )
    rep_ok = sync.sync_source(conn, "mol")
    assert rep_ok["status"] == "ok" and rep_ok["rows"] > 0
    rep_err = sync.sync_source(conn, "ndc")
    assert rep_err["status"] == "error"
    assert "boom" in rep_err["message"]
    # partial path: cbc with one bad dataset
    monkeypatch.setattr(
        sync, "fetch_source", lambda s: [("BAD01", b"{oops"), ("EF03M01", _text("cbc_EF03M01").encode())]
    )
    rep_part = sync.sync_source(conn, "cbc")
    assert rep_part["status"] == "partial"
    assert rep_part["rows"] > 0

    logs = conn.execute("SELECT source, status FROM sync_log ORDER BY id").fetchall()
    assert [(r["source"], r["status"]) for r in logs] == [
        ("mol", "ok"), ("ndc", "error"), ("cbc", "partial"),
    ]
    assert db.get_meta(conn, "sync.last_ok.mol") is not None
    assert db.get_meta(conn, "sync.last_ok.ndc") is None


def test_normalize_6digit_month():
    from bawan.macro.normalize import parse_date
    assert parse_date("198201") == "1982-01-01"
    assert parse_date("202603") == "2026-03-01"
    with pytest.raises(ValueError):
        parse_date("990101")  # 6-digit not starting 19/20 → unparseable


def test_lenient_range_value_parsed(conn):
    """BoT-style range targets ("4.25-4.50") store midpoint, raw kept."""
    from bawan.macro.normalize import parse_number
    from bawan.macro.parsers.common import Series
    s = Series(
        code="us:range",
        name="利率目標",
        unit="%",
        frequency="A",
        dims=[],
        obs=[("2024-01-01", (None, None, None, None), "4.25-4.50")],
    )
    rows = sync.store_series(conn, "bot", [s], lenient=True)
    assert rows == 1
    row = conn.execute(
        "SELECT value, raw FROM obs o JOIN indicator i ON o.indicator_id=i.id "
        "WHERE i.code='us:range'"
    ).fetchone()
    assert row["value"] == parse_number("4.25-4.50") == 4.375
    assert row["raw"] == "4.25-4.50"
