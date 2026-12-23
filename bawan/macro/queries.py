"""Read-side query helpers over the twei SQLite store (design.mcp.tools-v1).

Pure sqlite3 — no network, no server dependency — so every MCP tool is a thin
wrapper and the whole read surface is unit-testable offline.
"""
# twei port: verbatim from stock twei repo twei/twei/queries.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import json
import sqlite3

_IND_COLS = "i.id, i.source, i.code, i.name, i.unit, i.frequency, i.dims_json, i.start_date, i.end_date"


def _row_to_dict(row: sqlite3.Row, *, with_dims: bool = True) -> dict:
    d = dict(row)
    if with_dims and "dims_json" in d:
        d["dims"] = json.loads(d.pop("dims_json"))
    return d


def search_indicators(conn: sqlite3.Connection, query: str, limit: int = 20) -> list[dict]:
    """FTS5 search over indicator name/code/source; LIKE fallback for CJK
    substrings the default tokenizer cannot split (e.g. 失業 inside 失業率)."""
    q = query.strip()
    if not q:
        return []
    escaped = '"' + q.replace('"', '""') + '"'
    try:
        rows = conn.execute(
            f"SELECT {_IND_COLS} FROM indicator_fts f JOIN indicator i ON i.id = f.rowid "
            f"WHERE indicator_fts MATCH ? ORDER BY rank LIMIT ?",
            (escaped, limit),
        ).fetchall()
    except sqlite3.OperationalError:
        rows = []
    if not rows:
        like = f"%{q}%"
        rows = conn.execute(
            f"SELECT {_IND_COLS} FROM indicator i "
            f"WHERE i.name LIKE ? OR i.code LIKE ? OR i.source LIKE ? LIMIT ?",
            (like, like, like, limit),
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_indicator(conn: sqlite3.Connection, source: str, code: str) -> dict | None:
    row = conn.execute(
        f"SELECT {_IND_COLS} FROM indicator i WHERE i.source = ? AND i.code = ?",
        (source, code),
    ).fetchone()
    return _row_to_dict(row) if row else None


def get_observations(
    conn: sqlite3.Connection,
    indicator_id: int,
    start: str | None = None,
    end: str | None = None,
    limit: int = 1000,
    dims: tuple[str | None, str | None, str | None, str | None] | None = None,
) -> list[dict]:
    sql = "SELECT date, dim1, dim2, dim3, dim4, value, raw FROM obs WHERE indicator_id = ?"
    args: list = [indicator_id]
    if start:
        sql += " AND date >= ?"
        args.append(start)
    if end:
        sql += " AND date <= ?"
        args.append(end)
    if dims:
        for slot, v in zip(("dim1", "dim2", "dim3", "dim4"), dims, strict=False):
            if v is None:
                continue  # wildcard: slot not constrained
            sql += f" AND {slot} = ?"
            args.append(v)
    sql += " ORDER BY date LIMIT ?"
    args.append(limit)
    return [dict(r) for r in conn.execute(sql, args).fetchall()]


def latest_values(
    conn: sqlite3.Connection, source: str | None = None, limit: int = 50
) -> list[dict]:
    """Most recent observation per indicator (optionally one source)."""
    sql = f"""
        SELECT {_IND_COLS}, o.date, o.dim1, o.dim2, o.dim3, o.dim4, o.value, o.raw
        FROM indicator i
        JOIN obs o ON o.indicator_id = i.id
        JOIN (
            SELECT o2.indicator_id, MAX(o2.date) AS md FROM obs o2
            JOIN indicator i2 ON i2.id = o2.indicator_id
            {"WHERE i2.source = ?" if source else ""}
            GROUP BY o2.indicator_id
        ) t ON t.indicator_id = o.indicator_id AND t.md = o.date
        {"WHERE i.source = ?" if source else ""}
        ORDER BY i.source, i.code
        LIMIT ?
    """
    args: list = []
    if source:
        args.extend([source, source])
    args.append(limit)
    out = []
    for r in conn.execute(sql, args).fetchall():
        d = _row_to_dict(r)
        d["date"] = r["date"]
        d["value"] = r["value"]
        d["raw"] = r["raw"]
        out.append(d)
    return out


def sync_status(conn: sqlite3.Connection) -> dict:
    """Latest sync_log entry per source + bookkeeping counters."""
    logs = conn.execute(
        """
        SELECT s.source, s.started_at, s.finished_at, s.status, s.message, s.rows_upserted
        FROM sync_log s
        JOIN (SELECT source, MAX(id) AS mid FROM sync_log GROUP BY source) t
          ON t.mid = s.id
        ORDER BY s.source
        """
    ).fetchall()
    counts = {
        t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        for t in ("indicator", "obs", "raw_store")
    }
    return {
        "sources": [dict(r) for r in logs],
        "last_ok": {
            r["key"].removeprefix("sync.last_ok."): r["value"]
            for r in conn.execute("SELECT key, value FROM meta WHERE key LIKE 'sync.last_ok.%'")
        },
        "counts": counts,
    }
