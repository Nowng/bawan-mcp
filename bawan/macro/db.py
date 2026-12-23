"""SQLite storage layer: three-layer schema (design.storage.sqlite-three-layer).

- indicator: catalogue of series (source/code/name/unit/frequency/dims)
- obs: long-format observations keyed by (indicator, date, dim1..dim4)
- sync_log: per-source sync history (req.sync.local-cache)
- raw_store: latest raw payload per (source, key) (req.raw-payload-store)
- meta: per-source sync bookkeeping (e.g. publisher last_updated for skip logic)
"""
# twei port: verbatim from stock twei repo twei/twei/db.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS indicator (
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL,
    code TEXT NOT NULL,
    name TEXT NOT NULL,
    unit TEXT,
    frequency TEXT,
    dims_json TEXT NOT NULL DEFAULT '[]',
    start_date TEXT,
    end_date TEXT,
    UNIQUE (source, code)
);

CREATE VIRTUAL TABLE IF NOT EXISTS indicator_fts USING fts5(
    name, code, source,
    content='indicator', content_rowid='id'
);

CREATE TRIGGER IF NOT EXISTS indicator_ai AFTER INSERT ON indicator BEGIN
    INSERT INTO indicator_fts (rowid, name, code, source)
    VALUES (new.id, new.name, new.code, new.source);
END;

CREATE TRIGGER IF NOT EXISTS indicator_ad AFTER DELETE ON indicator BEGIN
    INSERT INTO indicator_fts (indicator_fts, rowid, name, code, source)
    VALUES ('delete', old.id, old.name, old.code, old.source);
END;

CREATE TRIGGER IF NOT EXISTS indicator_au AFTER UPDATE ON indicator BEGIN
    INSERT INTO indicator_fts (indicator_fts, rowid, name, code, source)
    VALUES ('delete', old.id, old.name, old.code, old.source);
    INSERT INTO indicator_fts (rowid, name, code, source)
    VALUES (new.id, new.name, new.code, new.source);
END;

CREATE TABLE IF NOT EXISTS obs (
    id INTEGER PRIMARY KEY,
    indicator_id INTEGER NOT NULL REFERENCES indicator(id) ON DELETE CASCADE,
    date TEXT NOT NULL,
    dim1 TEXT,
    dim2 TEXT,
    dim3 TEXT,
    dim4 TEXT,
    value REAL,
    raw TEXT,
    UNIQUE (indicator_id, date, dim1, dim2, dim3, dim4)
);

CREATE INDEX IF NOT EXISTS obs_ind_date ON obs (indicator_id, date);

CREATE TABLE IF NOT EXISTS sync_log (
    id INTEGER PRIMARY KEY,
    source TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    status TEXT NOT NULL DEFAULT 'running',
    message TEXT,
    rows_upserted INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS raw_store (
    source TEXT NOT NULL,
    key TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    payload TEXT NOT NULL,
    PRIMARY KEY (source, key)
);

CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def connect(path: str | Path) -> sqlite3.Connection:
    """Open (creating schema if needed) the twei SQLite database."""
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


def upsert_indicator(
    conn: sqlite3.Connection,
    source: str,
    code: str,
    name: str,
    unit: str | None = None,
    frequency: str | None = None,
    dims: list[str] | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> int:
    """Insert or update an indicator row; returns its id."""
    import json

    conn.execute(
        """
        INSERT INTO indicator (source, code, name, unit, frequency, dims_json,
                               start_date, end_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (source, code) DO UPDATE SET
            name = excluded.name,
            unit = excluded.unit,
            frequency = excluded.frequency,
            dims_json = excluded.dims_json,
            start_date = excluded.start_date,
            end_date = excluded.end_date
        """,
        (
            source,
            code,
            name,
            unit,
            frequency,
            json.dumps(dims or [], ensure_ascii=False),
            start_date,
            end_date,
        ),
    )
    row = conn.execute(
        "SELECT id FROM indicator WHERE source = ? AND code = ?", (source, code)
    ).fetchone()
    return int(row["id"])


def insert_obs(
    conn: sqlite3.Connection,
    indicator_id: int,
    date: str,
    dims: tuple[str | None, str | None, str | None, str | None],
    value: float | None,
    raw: str | None,
) -> None:
    """Upsert one observation; NULL dims are stored as '' for uniqueness."""
    d = [(x if x is not None else "") for x in dims]
    conn.execute(
        """
        INSERT INTO obs (indicator_id, date, dim1, dim2, dim3, dim4, value, raw)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT (indicator_id, date, dim1, dim2, dim3, dim4) DO UPDATE SET
            value = excluded.value,
            raw = excluded.raw
        """,
        (indicator_id, date, d[0], d[1], d[2], d[3], value, raw),
    )


def put_raw(conn: sqlite3.Connection, source: str, key: str, payload: str) -> None:
    from datetime import UTC, datetime

    conn.execute(
        """
        INSERT INTO raw_store (source, key, fetched_at, payload)
        VALUES (?, ?, ?, ?)
        ON CONFLICT (source, key) DO UPDATE SET
            fetched_at = excluded.fetched_at,
            payload = excluded.payload
        """,
        (source, key, datetime.now(UTC).isoformat(timespec="seconds"), payload),
    )


def set_meta(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        "INSERT INTO meta (key, value) VALUES (?, ?) "
        "ON CONFLICT (key) DO UPDATE SET value = excluded.value",
        (key, value),
    )


def get_meta(conn: sqlite3.Connection, key: str) -> str | None:
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None
