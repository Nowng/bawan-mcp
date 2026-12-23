"""Securities clearing-deposits CSV (證券劃撥存款) column-aware recompose parser.

design.parser.securities-recompose: the file's numeric cells contain
unquoted thousands separators, so a plain csv split misaligns columns
(`80/01,1,837,...` is really 1,837 split in two).

Two-pass strategy (merge-first is ambiguous for ~14/430 rows, e.g. a small
delta column value `-77` followed by a bare 3-digit column `958`):
  pass 1 — merge-first DP over every row; collect per-column medians
  pass 2 — min-cost DP where a value >100x off its column median is penalized
Iterate pass 2 until medians stabilize (max 3 rounds).
"""
# twei port: verbatim from stock twei repo twei/twei/parsers/securities.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import csv
import io
import math
import re
from functools import cache

from bawan.macro.normalize import parse_date
from bawan.macro.parsers.common import ParseError, Series

_VALUE_RE = re.compile(r"^-?\d+(?:,\d{3})*(?:\.\d+)?$")
_TOLERANCE = 1.0  # free band: one order of magnitude around the column median


def _to_float(v: str | None) -> float | None:
    if not v:
        return None
    try:
        return float(v.replace(",", ""))
    except ValueError:
        return None


def _log_cost(value: float | None, median: float | None) -> float:
    if value is None or median is None or abs(median) < 1e-9:
        return 0.0
    dev = abs(math.log10(abs(value) + 1) - math.log10(abs(median) + 1))
    return max(0.0, dev - _TOLERANCE)


def _split_row(fields: list[str], n_cols: int, medians: list[float | None] | None = None):
    """DP partitioning fields[1:] into exactly n_cols comma-mergeable values.

    With medians=None: merge-first, first valid parse wins (pass 1).
    With medians: min-cost parse; values far off their column median are
    penalized by _log_cost, plus a tiny epsilon per merge as tie-break
    (pass 2). Raises ParseError when no valid partition exists.
    """
    m = len(fields) - 1
    if m < n_cols:
        raise ParseError(f"row has {m} value fields, expected {n_cols}")

    scored = medians is not None

    @cache
    def dp(i: int, k: int):
        """Returns (cost, values tuple) or None."""
        if k == 0:
            if all(not fields[1 + j].strip() for j in range(i, m)):
                return (0.0, ())
            return None
        if i >= m:
            return None
        f = fields[1 + i].strip()
        best = None  # (cost, (value_str, ...))

        def col_cost(val):
            col = n_cols - k  # k counts REMAINING values; column index grows
            return _log_cost(_to_float(val), medians[col]) if scored and col < len(medians) else 0.0

        # option B: merge with following ,ddd groups
        joined = f
        j = i + 1
        while j < m and re.fullmatch(r"\d{3}", fields[1 + j].strip() or ""):
            joined = joined + "," + fields[1 + j].strip()
            if _VALUE_RE.match(joined):
                sub = dp(j + 1, k - 1)
                if sub is not None:
                    c = sub[0] + col_cost(joined) + 1e-6
                    cand = (c, (joined,) + sub[1])
                    if best is None or cand[0] < best[0]:
                        best = cand
            j += 1
        # option A: take this field alone
        if f == "" or _VALUE_RE.match(f):
            sub = dp(i + 1, k - 1)
            if sub is not None:
                c = sub[0] + col_cost(f)
                cand = (c, ((f or None),) + sub[1])
                if best is None or cand[0] < best[0]:
                    best = cand
        return best

    out = dp(0, n_cols)
    if out is None:
        raise ParseError(f"cannot recompose row into {n_cols} columns: {fields}")
    return list(out[1])


def parse_securities(payload: str) -> list[Series]:
    text = payload.replace("\r\n", "\n").lstrip("\ufeff")
    rows = list(csv.reader(io.StringIO(text)))
    rows = [r for r in rows if any(c.strip() for c in r)]
    if not rows:
        raise ParseError("empty securities CSV")
    header = rows[0]
    n_cols = len(header)
    while n_cols > 0 and not header[n_cols - 1].strip():
        n_cols -= 1
    names = [h.strip() for h in header[:n_cols]]
    if "年月" not in names[0]:
        raise ParseError(f"unexpected securities header: {names}")
    n_vals = n_cols - 1

    raw_rows = [(r[0].strip(), r) for r in rows[1:]]

    # pass 1: merge-first
    parsed = [(d, _split_row(r, n_vals)) for d, r in raw_rows]

    def medians_of(parsed_rows):
        meds = []
        for k in range(n_vals):
            vals = [
                _to_float(v[k]) for _, vs in parsed_rows for v in [vs] if _to_float(v[k]) is not None
            ]
            if vals:
                vals.sort()
                meds.append(vals[len(vals) // 2])
            else:
                meds.append(None)
        return meds

    meds = medians_of(parsed)
    # pass 2: range-constrained reparse until medians stabilize (max 3 rounds)
    for _ in range(3):
        new_parsed = [(d, _split_row(r, n_vals, meds)) for d, r in raw_rows]
        new_meds = medians_of(new_parsed)
        parsed = new_parsed
        if new_meds == meds:
            break
        meds = new_meds

    series: list[Series] = []
    for col_idx in range(1, n_cols):
        obs = []
        for raw_date, values in parsed:
            period = parse_date(raw_date)
            if period is None:
                raise ParseError(f"unparseable 年月: {raw_date!r}")
            obs.append((period, (None, None, None, None), values[col_idx - 1] or ""))
        series.append(
            Series(
                code=f"COL{col_idx - 1:02d}",
                name=names[col_idx],
                unit=None,
                frequency="M",
                dims=[],
                obs=obs,
            )
        )
    return series
