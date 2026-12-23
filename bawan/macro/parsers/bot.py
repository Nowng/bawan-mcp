"""BoT (央行) international indicators — euro area & US (data.gov.tw JSON).

Two payloads under one source ("bot"), keys "euro"/"us". Wide row objects;
date key "年月" (bare year, annual); lenient mode: rate targets like
"4.25-4.50" are ranges — kept as raw text, stored value = midpoint
(parse_number range support).
"""
# twei port: verbatim from stock twei repo twei/twei/parsers/bot.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import json

from bawan.macro.parsers.common import ParseError
from bawan.macro.parsers.wide import series_from_records

DATE_KEY = "年月"


def parse_bot(payload: str, tag: str) -> list:
    try:
        records = json.loads(payload)
    except json.JSONDecodeError as e:
        raise ParseError(f"BoT {tag} JSON decode failed: {e}") from e
    if not isinstance(records, list):
        raise ParseError(f"BoT {tag} payload is not a JSON array")
    return series_from_records(
        records, DATE_KEY, frequency="A", lenient=True, code_prefix=f"{tag}:"
    )
