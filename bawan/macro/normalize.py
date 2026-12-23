"""Value normalization rules (design.normalize.roc-dates).

Tw government data sources share a set of quirks:
- ROC calendar years in dates (民國年), various formats
- four spellings of "missing": "-", ".", "…", ""
- thousands-separator commas inside numeric strings
- everything arrives as strings
"""
# twei port: verbatim from stock twei repo twei/twei/normalize.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import re

MISSING_MARKERS = {"", "-", ".", "…", "...", "－", "--", "n.a.", "NA", "N/A"}

_ROC_OFFSET = 1911


def is_missing(s: str | None) -> bool:
    return s is None or s.strip() in MISSING_MARKERS


def _roc_year(y: int) -> int:
    """ROC year -> western. Years <= 1911 are treated as already western."""
    return y + _ROC_OFFSET if y < 1911 else y


def _iso(y: int, m: int | None, d: int | None) -> str:
    y = _roc_year(y)
    m = m or 1
    d = d or 1
    if 1 <= m <= 12 and 1 <= d <= 31:
        return f"{y:04d}-{m:02d}-{d:02d}"
    raise ValueError(f"invalid date parts: {y}/{m}/{d}")


def parse_date(s: str | None) -> str | None:
    """Parse a source date string into ISO (YYYY-MM-DD), or None if missing.

    Handles ROC dates. When only year+month are present the day defaults to 01,
    so monthly indicators sort correctly; `raw` in obs keeps the original text.
    Raises ValueError on unparseable non-missing input (fail loud, per gate rules).
    """
    if is_missing(s):
        return None
    t = s.strip()
    m = re.match(r"^(\d{2,3})/(\d{1,2})(?:/(\d{1,2}))?$", t)
    if m:
        return _iso(int(m.group(1)), int(m.group(2)),
                    int(m.group(3)) if m.group(3) else None)
    m = re.match(r"^(\d{4})-(\d{1,2})(?:-(\d{1,2}))?$", t)
    if m:
        y, mo = int(m.group(1)), int(m.group(2))
        d = int(m.group(3)) if m.group(3) else 1
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{y:04d}-{mo:02d}-{d:02d}"
        raise ValueError(f"invalid date parts: {t!r}")
    if re.fullmatch(r"\d{8}", t):  # western yyyyMMdd (cbc daily)
        return f"{t[:4]}-{t[4:6]}-{t[6:]}"
    if re.fullmatch(r"\d{6}", t) and t[:2] in ("19", "20"):  # western yyyyMM (ndc)
        return f"{t[:4]}-{t[4:6]}-01"
    if re.fullmatch(r"\d{7}", t):
        # western yyyyMMdd when prefixed 19/20; otherwise ROC yyMMdd
        if t[:2] in ("19", "20"):
            return f"{t[:4]}-{t[4:6]}-{t[6:]}"
        return _iso(int(t[:3]), int(t[3:5]), int(t[5:7]))
    m = re.match(r"^(\d{4})M(\d{2})$", t)  # cbc monthly period e.g. 1987M05
    if m:
        return f"{m.group(1)}-{m.group(2)}-01"
    m = re.match(r"^(\d{4})Q([1-4])$", t)  # cbc quarterly period e.g. 1987Q2
    if m:
        q = int(m.group(2))
        return f"{m.group(1)}-{(q - 1) * 3 + 1:02d}-01"
    if re.fullmatch(r"\d{4}", t):  # bare western year (cbc yearly)
        return f"{t}-01-01"
    if re.fullmatch(r"\d{5}", t):
        return _iso(int(t[:3]), int(t[3:5]), None)
    m = re.match(r"^(\d{2,3})年(\d{1,2})月(?:(\d{1,2})日?)?$", t)
    if m:
        return _iso(int(m.group(1)), int(m.group(2)),
                    int(m.group(3)) if m.group(3) else None)
    raise ValueError(f"unparseable date: {s!r}")


_NUM_RE = re.compile(r"^-?\d+(?:\.\d+)?$")
_REVISION_RE = re.compile(r"^[rp]\s+", re.IGNORECASE)  # 政府統計修訂/初步標記 e.g. "r 12.95"
_RANGE_RE = re.compile(r"^(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)$")  # 利率目標區間 e.g. "4.25-4.50"


def parse_number(s: str | None) -> float | None:
    """Parse a numeric string, tolerating thousands separators. None if missing.

    Leading revision markers ("r 12.95" = revised, "p …" = preliminary) are
    stripped; the raw text stored in obs keeps the marker. Positive ranges
    ("4.25-4.50", e.g. BoT 利率目標區間) parse to the midpoint (4.375);
    negative numbers and mixed text never match the range pattern.
    """
    if is_missing(s):
        return None
    t = _REVISION_RE.sub("", s.strip()).replace(",", "")
    if _NUM_RE.match(t):
        return float(t)
    m = _RANGE_RE.match(t)
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2
    raise ValueError(f"unparseable number: {s!r}")


def clean_dim(s: str | None) -> str | None:
    """Normalize a dimension label; missing markers become None (stored as '')."""
    if is_missing(s):
        return None
    return s.strip()
