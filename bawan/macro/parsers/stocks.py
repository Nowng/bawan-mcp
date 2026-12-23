"""Listed / OTC stock valuation snapshots (data.gov.tw JSON).

Two payloads under one source ("stocks"), keys "listed"/"otc". Wide row
objects; date key "年月" (yyyyMM); "公告日期" is publication metadata
(identical across rows in a snapshot) and is skipped. Only ~3 rolling rows
per fetch — history accumulates via repeated sync (design.sync.full-refresh).
"""
# twei port: verbatim from stock twei repo twei/twei/parsers/stocks.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import json

from bawan.macro.parsers.common import ParseError
from bawan.macro.parsers.wide import series_from_records

DATE_KEY = "年月"


def parse_stocks(payload: str, tag: str) -> list:
    try:
        records = json.loads(payload)
    except json.JSONDecodeError as e:
        raise ParseError(f"stocks {tag} JSON decode failed: {e}") from e
    if not isinstance(records, list):
        raise ParseError(f"stocks {tag} payload is not a JSON array")
    return series_from_records(
        records, DATE_KEY, frequency="M", skip_keys=("公告日期",),
        code_prefix=f"{tag}:",
    )
