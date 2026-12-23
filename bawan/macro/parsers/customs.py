"""Customs import/export values (財政部關稅署, opendata.customs.gov.tw).

Despite the .json URL the payload is a quoted CSV with BOM. Columns:
年度 (ROC), 月份, seven numeric columns (新臺幣千元), 備註 (text, skipped).
"""
# twei port: verbatim from stock twei repo twei/twei/parsers/customs.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import csv
import io

from bawan.macro.normalize import parse_date
from bawan.macro.parsers.common import ParseError, Series

SKIP = {"年度", "月份", "備註"}


def parse_customs(payload: str) -> list:
    text = payload.replace("\r\n", "\n").lstrip("\ufeff")
    rows = [r for r in csv.reader(io.StringIO(text)) if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise ParseError("customs CSV too short")
    header = [h.strip() for h in rows[0]]
    value_cols = [i for i, h in enumerate(header) if h and h not in SKIP]
    if not value_cols:
        raise ParseError(f"customs: no value columns in header {header}")

    out: list[Series] = []
    for i in value_cols:
        name = header[i]
        obs: list[tuple[str, tuple, str | None]] = []
        for r in rows[1:]:
            if i >= len(r):
                raise ParseError(f"customs row short: {r}")
            try:
                d = parse_date(f"{r[0].strip()}/{r[1].strip()}")
            except ValueError as e:
                raise ParseError(f"customs date {r[:2]!r}: {e}") from e
            if d is None:
                raise ParseError(f"customs row without date: {r[:2]!r}")
            cell = r[i].strip()
            obs.append((d, (None, None, None, None), cell or None))
        out.append(
            Series(code=name, name=name, unit=None, frequency="M", dims=[], obs=obs)
        )
    return out
