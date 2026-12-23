"""Central Bank of China (央行) generic Cartesian parser — design.parser.cbc-cartesian.

Verified at spike time against all 200 dataset codes: every dataSets row has
exactly 1 + (Table1 × Table2 × … × TableN) columns, i.e. the value columns are
the Cartesian product of the structure table labels, with the last table
varying fastest (SDMX convention).

Payload shape:
    {"meta": {title, filename, units, last_updated, ...},
     "data": {"structure": {"Table1": [{"data": label}, ...], ...},
              "dataSets": [[period, v1, v2, ...], ...]}}
"""
# twei port: verbatim from stock twei repo twei/twei/parsers/cbc.py @ 031701e (MIT © 2026 Nowng), except import prefix twei.* → bawan.macro.* (plan: stock/bawan/2026-12-17-bawan-twei-merge-plan.md §2).

from __future__ import annotations

import itertools
import json
import re

from bawan.macro.normalize import parse_date
from bawan.macro.parsers.common import ParseError, Series

_MAX_DIMS = 4
_FREQ_CHARS = {"M": "M", "D": "D", "Q": "Q", "Y": "Y"}


def dataset_code(filename: str) -> str:
    """'EF03M01.px' -> 'EF03M01'."""
    return filename.rsplit(".", 1)[0].strip()


def infer_frequency(code: str) -> str | None:
    """CBC codes embed a period letter, e.g. EF03M01 -> M, BP01D01 -> D."""
    for ch in code:
        if ch in _FREQ_CHARS:
            return _FREQ_CHARS[ch]
    return None


def _table_order(structure: dict) -> list[str]:
    keys = list(structure.keys())
    try:
        return sorted(keys, key=lambda k: int(re.sub(r"\D", "", k) or 0))
    except ValueError:  # pragma: no cover - structure keys are TableN by contract
        raise ParseError(f"unrecognized structure keys: {keys}")


def parse_cbc(payload: str) -> Series:
    doc = json.loads(payload)
    try:
        meta = doc["meta"]
        rows = doc["data"]["dataSets"]
        structure = doc["data"].get("structure") or {}
    except (KeyError, TypeError) as e:
        raise ParseError(f"missing expected keys in CBC payload: {e}") from e

    code = dataset_code(meta.get("filename", ""))
    if not code:
        raise ParseError("CBC payload has no meta.filename")

    tkeys = _table_order(structure)
    tables = [[c["data"] for c in structure[k]] for k in tkeys]
    combos = list(itertools.product(*tables)) if tables else [()]
    if len(tables) > _MAX_DIMS:
        raise ParseError(f"{code}: {len(tables)} tables exceed dim1..dim4 capacity")

    if rows:
        expected_cols = 1 + len(combos)
        for i, row in enumerate(rows):
            if len(row) != expected_cols:
                raise ParseError(
                    f"{code}: row {i} has {len(row)} cols, expected {expected_cols}"
                )

    obs = []
    for row in rows:
        period = parse_date(str(row[0]).strip())
        if period is None:
            raise ParseError(f"{code}: unparseable period {row[0]!r}")
        for combo, raw in zip(combos, row[1:], strict=False):
            dims = tuple(
                (combo[j] if j < len(combo) else None) for j in range(_MAX_DIMS)
            )
            obs.append((period, dims, str(raw).strip()))

    title = str(meta.get("title") or code)
    # title like "1.重要金融指標(續)依期間" — strip leading enumeration
    title = re.sub(r"^\d+\.", "", title)
    units = meta.get("units")
    return Series(
        code=code,
        name=title,
        unit=str(units) if units else None,
        frequency=infer_frequency(code),
        dims=list(tkeys),
        obs=obs,
    )
