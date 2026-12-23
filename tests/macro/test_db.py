from bawan.macro.db import (
    connect,
    get_meta,
    insert_obs,
    put_raw,
    set_meta,
    upsert_indicator,
)
from bawan.macro.queries import get_observations


def test_schema_creates_tables(tmp_path):
    conn = connect(tmp_path / "t.db")
    names = {
        r["name"]
        for r in conn.execute("SELECT name FROM sqlite_master WHERE type IN ('table','view')")
    }
    assert {"indicator", "obs", "sync_log", "raw_store", "meta"} <= names
    assert any("indicator_fts" in n for n in names)


def test_upsert_indicator_idempotent(tmp_path):
    conn = connect(tmp_path / "t.db")
    i1 = upsert_indicator(conn, "cbc", "EF03M01", "金融準備", unit="億元", frequency="M",
                          dims=["業務別"])
    i2 = upsert_indicator(conn, "cbc", "EF03M01", "金融準備(更新)", unit="億元", frequency="M",
                          dims=["業務別"])
    assert i1 == i2
    row = conn.execute("SELECT name FROM indicator WHERE id = ?", (i1,)).fetchone()
    assert row["name"] == "金融準備(更新)"


def test_fts_finds_indicator(tmp_path):
    conn = connect(tmp_path / "t.db")
    upsert_indicator(conn, "cbc", "EF03M01", "準備貨幣", unit="億元")
    rows = conn.execute(
        "SELECT i.name FROM indicator_fts f JOIN indicator i ON i.id = f.rowid "
        "WHERE indicator_fts MATCH ?", ("準備貨幣",)
    ).fetchall()
    assert len(rows) == 1


def test_insert_obs_upsert(tmp_path):
    conn = connect(tmp_path / "t.db")
    iid = upsert_indicator(conn, "ndc", "G04", "燈號")
    insert_obs(conn, iid, "2023-01-01", (None, None, None, None), 2.0, "2")
    insert_obs(conn, iid, "2023-01-01", (None, None, None, None), 3.0, "3")
    rows = conn.execute("SELECT value FROM obs WHERE indicator_id = ?", (iid,)).fetchall()
    assert len(rows) == 1 and rows[0]["value"] == 3.0


def test_get_observations_partial_dims_wildcard(tmp_path):
    conn = connect(tmp_path / "t.db")
    iid = upsert_indicator(conn, "cbc", "EF19M01", "M1B",
                          dims=["Table1", "Table2"])
    insert_obs(conn, iid, "2026-09-01", ("貨幣機構", "年增率", None, None), 5.1, "5.1")
    insert_obs(conn, iid, "2026-09-01", ("貨幣機構", "原始值", None, None), 90000.0, "90,000")
    insert_obs(conn, iid, "2026-09-01", ("存款機構", "年增率", None, None), 4.0, "4.0")
    # partial dims: None slots are wildcards (regression: used to match '')
    rows = get_observations(conn, iid, dims=(None, "年增率", None, None))
    assert [r["value"] for r in rows] == [5.1, 4.0]
    rows = get_observations(conn, iid, dims=("貨幣機構", None, None, None))
    assert [r["value"] for r in rows] == [5.1, 90000.0]
    # full dims filter still exact
    rows = get_observations(conn, iid, dims=("貨幣機構", "年增率", None, None))
    assert [r["value"] for r in rows] == [5.1]


def test_raw_store_and_meta(tmp_path):
    conn = connect(tmp_path / "t.db")
    put_raw(conn, "cbc", "EF03M01", '{"a":1}')
    put_raw(conn, "cbc", "EF03M01", '{"a":2}')
    rows = conn.execute("SELECT payload FROM raw_store").fetchall()
    assert len(rows) == 1 and rows[0]["payload"] == '{"a":2}'
    set_meta(conn, "cbc.last_updated", "2026-12-01")
    assert get_meta(conn, "cbc.last_updated") == "2026-12-01"
