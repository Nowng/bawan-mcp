"""Sync layer: fetch sources, parse, store (req.sync.local-cache,
design.sync.full-refresh).

v1 policy: full re-fetch of every source on each sync (CBC ~24 MB takes
minutes); per-source isolation — one failing source never blocks the others
(constraint.datagov.snapshot-instability). Rolling-window sources (MOL, BoT,
stocks) accumulate history across syncs; obs upsert keeps them stable.

Raw payloads are kept in raw_store (req.raw-payload-store) so re-parsing
never requires re-fetching.
"""
# twei port: from stock twei repo twei/twei/sync.py @ 031701e (MIT © 2026 Nowng).
# Deviations: import prefix twei.* → bawan.macro.*; D2 DB path via env BAWAN_MACRO_DB
# (default <root>/macro.db, was hardcoded repo-root twei.db); CATALOG_PATH moved into
# bawan/macro/data/; CLI prog bawan-macro-sync; cbc verify=False comment expanded.
# Spec: bawan.macro.twei-merge.storage-sync / cbc-cert-constraint.

from __future__ import annotations

import json
import os
from datetime import UTC, datetime
from pathlib import Path

import httpx

from bawan.macro import db
from bawan.macro.normalize import is_missing, parse_number
from bawan.macro.parsers.bot import parse_bot
from bawan.macro.parsers.cbc import parse_cbc
from bawan.macro.parsers.common import ParseError, Series
from bawan.macro.parsers.customs import parse_customs
from bawan.macro.parsers.mol import parse_mol
from bawan.macro.parsers.ndc import parse_ndc
from bawan.macro.parsers.securities import parse_securities
from bawan.macro.parsers.stocks import parse_stocks

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) twei/0.1"}


def default_db_path() -> Path:
    """Macro cache DB location: env ``BAWAN_MACRO_DB``, else ``<bawan-mcp root>/macro.db``.

    twei deviation D2: twei hardcoded repo-root ``twei.db``; bawan resolves via env first
    (spec bawan.macro.twei-merge.storage-sync; plan §2).
    """
    env = os.environ.get("BAWAN_MACRO_DB")
    if env:
        return Path(env)
    return Path(__file__).resolve().parent.parent.parent / "macro.db"


DEFAULT_DB = default_db_path()
CATALOG_PATH = Path(__file__).resolve().parent / "data" / "cbc_catalog.json"

URLS = {
    "cbc_api": "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName={code}",
    # constraint.cbc.cert-chain: cpx.cbc.gov.tw serves an incomplete chain
    "securities": (
        "https://www.cbc.gov.tw/public/data/OpenData/%E7%B6%93%E7%A0%94%E8%99%95/"
        "%E8%AD%89%E5%88%B8%E5%8A%83%E6%92%A5%E4%B8%8A%E7%B6%B2%E8%B3%87%E6%96%99.csv"
    ),
    "ndc": (
        "https://ws.ndc.gov.tw/Download.ashx?u=LzAwMS9hZG1pbmlzdHJhdG9yLzEwL3JlbGZpbGUv"
        "NTc4MS82MzkyL2VhMjM1YmQ5LWQwNTItNGE2OS1hYmZjLWQ1Yzc4NWQzZDBlMi56aXA%3d"
        "&n=5pmv5rCj5oyH5qiZ5Y%2bK54eI6JmfLnppcA%3d%3d&icon=.zip"
    ),
    "mol": "https://apiservice.mol.gov.tw/OdService/download/A17030000J-000016-xC8",
    "bot_euro": (
        "https://quality.data.gov.tw/dq_download_json.php?nid=46661"
        "&md5_url=8e03806547e6011a56f0d4d980f7ba00"
    ),
    "bot_us": (
        "https://quality.data.gov.tw/dq_download_json.php?nid=46661"
        "&md5_url=7f35a77066fb282a0e52a69e865b1a15"
    ),
    "customs": "https://opendata.customs.gov.tw/data/6053/csv.csv",
    "stocks_listed": (
        "https://quality.data.gov.tw/dq_download_json.php?nid=104039"
        "&md5_url=7a6002a6fd731b01b494a1685b9d42dc"
    ),
    "stocks_otc": (
        "https://quality.data.gov.tw/dq_download_json.php?nid=130035"
        "&md5_url=e2b157f6db833965956d5a821361ec92"
    ),
}

SOURCES = ("cbc", "securities", "ndc", "mol", "bot", "customs", "stocks")


def fetch(url: str, *, verify: bool = True, timeout: float = 120.0) -> bytes:
    r = httpx.get(url, headers=UA, verify=verify, timeout=timeout, follow_redirects=True)
    r.raise_for_status()
    return r.content


def _decode(payload: bytes | str) -> str:
    if isinstance(payload, str):
        return payload
    for enc in ("utf-8-sig", "utf-8", "big5", "cp950"):
        try:
            return payload.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ParseError("undecodable payload")


# ---------------------------------------------------------------- store ----

def store_series(conn, source: str, series_list: list[Series], *, lenient: bool = False) -> int:
    """Persist parsed series; returns obs row count."""
    rows = 0
    for s in series_list:
        dates = [d for d, _, _ in s.obs]
        iid = db.upsert_indicator(
            conn, source, s.code, s.name, s.unit, s.frequency, s.dims,
            start_date=min(dates) if dates else None,
            end_date=max(dates) if dates else None,
        )
        for date, dims, raw in s.obs:
            value = None
            if not is_missing(raw):
                try:
                    value = parse_number(raw)
                except ValueError:
                    if not lenient:
                        raise ParseError(f"{source}/{s.code}: bad value {raw!r} at {date}")
            db.insert_obs(conn, iid, date, dims, value, None if is_missing(raw) else raw)
            rows += 1
    return rows


# --------------------------------------------------------------- parse ----

def sync_payloads(conn, source: str, items: list[tuple[str, bytes | str]]) -> dict:
    """Parse + store a batch of fetched payloads. items = [(key, payload)].

    CBC datasets are isolated per-dataset: one bad dataset is recorded in the
    returned 'errors' list without aborting the other 199.
    """
    result = {"rows": 0, "errors": []}
    for key, payload in items:
        try:
            if source == "cbc":
                s = parse_cbc(_decode(payload))
                db.put_raw(conn, source, key, _decode(payload))
                result["rows"] += store_series(conn, source, [s])
            elif source == "securities":
                text = _decode(payload)
                db.put_raw(conn, source, key, text)
                result["rows"] += store_series(conn, source, parse_securities(text))
            elif source == "ndc":
                raw_bytes = payload if isinstance(payload, bytes) else payload.encode("utf-8")
                db.put_raw(conn, source, key, "(binary zip — see raw_store note)")
                result["rows"] += store_series(conn, source, parse_ndc(raw_bytes), lenient=True)
            elif source == "mol":
                text = _decode(payload)
                db.put_raw(conn, source, key, text)
                result["rows"] += store_series(conn, source, parse_mol(text))
            elif source == "bot":
                text = _decode(payload)
                db.put_raw(conn, source, key, text)
                result["rows"] += store_series(conn, source, parse_bot(text, key), lenient=True)
            elif source == "customs":
                text = _decode(payload)
                db.put_raw(conn, source, key, text)
                result["rows"] += store_series(conn, source, parse_customs(text))
            elif source == "stocks":
                text = _decode(payload)
                db.put_raw(conn, source, key, text)
                result["rows"] += store_series(conn, source, parse_stocks(text, key))
            else:
                raise ParseError(f"unknown source {source!r}")
        except (ParseError, ValueError) as e:
            result["errors"].append({"key": key, "error": str(e)})
    return result


# ---------------------------------------------------------------- fetch ----

def fetch_source(source: str) -> list[tuple[str, bytes]]:
    """Download all payloads for a source. Raises on hard failure."""
    if source == "cbc":
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        out = []
        for entry in catalog:
            code = entry["code"]
            # constraint cbc-cert-chain (spec bawan.macro.twei-merge.cbc-cert-constraint):
            # cpx.cbc.gov.tw serves an incomplete cert chain; verify=False is scoped to this
            # source only and must never be applied to other fetches.
            out.append((code, fetch(URLS["cbc_api"].format(code=code), verify=False)))
        return out
    if source == "securities":
        return [("securities.csv", fetch(URLS["securities"]))]
    if source == "ndc":
        return [("cycle.zip", fetch(URLS["ndc"]))]
    if source == "mol":
        return [("monthly.json", fetch(URLS["mol"]))]
    if source == "bot":
        return [("euro", fetch(URLS["bot_euro"])), ("us", fetch(URLS["bot_us"]))]
    if source == "customs":
        return [("export.csv", fetch(URLS["customs"]))]
    if source == "stocks":
        return [
            ("listed", fetch(URLS["stocks_listed"])),
            ("otc", fetch(URLS["stocks_otc"])),
        ]
    raise ParseError(f"unknown source {source!r}")


# ----------------------------------------------------------------- run ----

def sync_source(conn, source: str) -> dict:
    """Fetch + parse + store one source; records a sync_log row. Never raises
    for source-level failures (per-source isolation); returns a report dict."""
    started = datetime.now(UTC).isoformat(timespec="seconds")
    conn.execute(
        "INSERT INTO sync_log (source, started_at, status) VALUES (?, ?, 'running')",
        (source, started),
    )
    log_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    try:
        items = fetch_source(source)
        result = sync_payloads(conn, source, items)
        status = "ok" if not result["errors"] else "partial"
        message = json.dumps(result["errors"][:20], ensure_ascii=False)
        rows = result["rows"]
        db.set_meta(conn, f"sync.last_ok.{source}", started)
    except Exception as e:  # noqa: BLE001 — per-source isolation is the design (constraint.datagov.snapshot-instability)
        status, message, rows = "error", f"{type(e).__name__}: {e}", 0
    conn.execute(
        "UPDATE sync_log SET finished_at = ?, status = ?, message = ?, rows_upserted = ? "
        "WHERE id = ?",
        (datetime.now(UTC).isoformat(timespec="seconds"), status, message, rows, log_id),
    )
    conn.commit()
    return {"source": source, "status": status, "rows": rows, "message": message}


def sync_all(conn, sources: list[str] | None = None) -> list[dict]:
    reports = []
    for source in sources or SOURCES:
        reports.append(sync_source(conn, source))
    return reports


def main(argv: list[str] | None = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="bawan-macro-sync")
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--source", action="append", choices=SOURCES)
    args = ap.parse_args(argv)
    conn = db.connect(args.db)
    for rep in sync_all(conn, args.source):
        print(f"{rep['source']}: {rep['status']} rows={rep['rows']} {rep['message'][:120]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
