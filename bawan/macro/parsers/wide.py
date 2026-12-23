"""Generic parser for wide table-of-records sources (MOL / BoT / stocks JSON).

Many TW open-data endpoints publish a JSON array of row objects where one key
holds the period and every other key is one indicator ("wide" layout). This
module converts such records into one Series per column.

- date column: parsed via normalize.parse_date (fail loud on garbage)
- missing markers ("…", "-", …): value None, raw None
- lenient=False: non-numeric cell raises ParseError (structured sources)
- lenient=True: non-numeric cell keeps raw text, value None (text signals,
  interest-rate ranges like "4.25-4.50")
- unit: trailing parenthesized fragment of the column name, e.g.
  "失業率（百分比）" -> unit "百分比"
"""
# twei port: verbatim from stock twei repo twei/twei/parsers/wide.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import re

from bawan.macro.normalize import clean_dim, is_missing, parse_date, parse_number
from bawan.macro.parsers.common import ParseError, Series

_UNIT_RE = re.compile(r"[（(]([^（）()]+)[）)]\s*$")


def extract_unit(name: str) -> str | None:
    m = _UNIT_RE.search(name)
    return m.group(1).strip() if m else None


def series_from_records(
    records: list[dict],
    date_key: str,
    frequency: str,
    lenient: bool = False,
    skip_keys: tuple[str, ...] = (),
    code_prefix: str = "",
) -> list[Series]:
    """Convert wide records (list of dicts) to one Series per non-date column."""
    if not records:
        raise ParseError("no records")
    columns = [k for k in records[0] if k != date_key and k not in skip_keys]
    if not columns:
        raise ParseError(f"no value columns besides date key {date_key!r}")
    dates: list[str | None] = []
    for i, r in enumerate(records):
        d = parse_date(r.get(date_key))
        if d is None:
            raise ParseError(f"record {i}: missing {date_key!r}")
        dates.append(d)

    out: list[Series] = []
    for col in columns:
        obs: list[tuple[str, tuple, str | None]] = []
        for r, d in zip(records, dates, strict=True):
            v = r.get(col)
            v = clean_dim(v if isinstance(v, str) else None)
            if is_missing(v):
                obs.append((d, (None, None, None, None), None))
                continue
            try:
                parse_number(v)  # validate; store raw string, value parsed later
            except ValueError:
                if not lenient:
                    raise ParseError(f"unparseable value for {col!r}: {v!r}")
            obs.append((d, (None, None, None, None), v))
        out.append(
            Series(
                code=f"{code_prefix}{col}",
                name=col,
                unit=extract_unit(col),
                frequency=frequency,
                dims=[],
                obs=obs,
            )
        )
    return out
