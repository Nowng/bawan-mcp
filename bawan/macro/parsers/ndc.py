"""NDC business-cycle indicators (國發會景氣指標, zip of CSVs).

The zip holds a manifest plus one data CSV per table
(景氣指標與燈號, 景氣對策信號構成項目, 領先/同時/落後指標構成項目) and
schema-*.csv metadata files (skipped). Every data CSV is wide with a "Date"
column (western yyyyMM) and numeric columns; the 景氣指標與燈號 table also
has text columns (景氣對策信號 = 紅/藍黃綠…, 綜合分數 numeric) → lenient.

Series codes are namespaced by file stem so tables never collide inside the
"ndc" source.
"""
# twei port: verbatim from stock twei repo twei/twei/parsers/ndc.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import csv
import io
import zipfile

from bawan.macro.normalize import parse_date
from bawan.macro.parsers.common import ParseError, Series

SKIP_PREFIXES = ("schema-",)
SKIP_NAMES = {"manifest.csv"}


def _parse_csv(text: str, code_prefix: str) -> list:
    rows = [r for r in csv.reader(io.StringIO(text)) if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise ParseError(f"{code_prefix}: CSV too short")
    header = [h.strip() for h in rows[0]]
    if not header or header[0] != "Date":
        raise ParseError(f"{code_prefix}: unexpected header {header[:3]}")
    value_cols = list(range(1, len(header)))
    out: list[Series] = []
    for i in value_cols:
        name = header[i]
        obs: list[tuple[str, tuple, str | None]] = []
        for r in rows[1:]:
            d = parse_date(r[0].strip())
            if d is None:
                raise ParseError(f"{code_prefix}: row without date: {r[:1]!r}")
            cell = r[i].strip() if i < len(r) else ""
            obs.append((d, (None, None, None, None), cell or None))
        out.append(
            Series(
                code=f"{code_prefix}:{name}",
                name=f"{code_prefix}·{name}",
                unit=None,
                frequency="M",
                dims=[],
                obs=obs,
            )
        )
    return out


def parse_ndc(payload: bytes) -> list:
    try:
        zf = zipfile.ZipFile(io.BytesIO(payload))
    except zipfile.BadZipFile as e:
        raise ParseError(f"NDC zip unreadable: {e}") from e
    out: list[Series] = []
    names = zf.namelist()
    data_files = [
        n for n in names
        if n.endswith(".csv") and n not in SKIP_NAMES
        and not any(n.startswith(p) for p in SKIP_PREFIXES)
    ]
    if not data_files:
        raise ParseError("NDC zip contains no data CSVs")
    for n in data_files:
        stem = n.rsplit("/", 1)[-1].removesuffix(".csv")
        raw = zf.read(n)
        for enc in ("utf-8-sig", "utf-8", "big5", "cp950"):
            try:
                text = raw.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            raise ParseError(f"NDC {n}: undecodable")
        out.extend(_parse_csv(text, stem))
    return out
