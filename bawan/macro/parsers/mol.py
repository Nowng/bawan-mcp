"""MOL monthly domestic economic indicators (內政部月度經濟指標).

Source: apiservice.mol.gov.tw OdService download — JSON array of wide row
objects; date key "日期（月別）" (e.g. "202505"); missing marker "…".
"""
# twei port: verbatim from stock twei repo twei/twei/parsers/mol.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import json

from bawan.macro.parsers.common import ParseError
from bawan.macro.parsers.wide import series_from_records

DATE_KEY = "日期（月別）"


def parse_mol(payload: str) -> list:
    try:
        records = json.loads(payload)
    except json.JSONDecodeError as e:
        raise ParseError(f"MOL JSON decode failed: {e}") from e
    if not isinstance(records, list):
        raise ParseError("MOL payload is not a JSON array")
    return series_from_records(records, DATE_KEY, frequency="M")
