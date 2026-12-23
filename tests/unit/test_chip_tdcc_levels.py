"""Unit tests for the TDCC level constants and the LevelHolding record (bawan/sources/tdcc/levels.py).

Faithful port of TWSEMCPServer/sources/tdcc/levels.py: 持股分級 1–17 with ADJUSTMENT = 16 (差異數調整)
and TOTAL = 17 (合計), and the frozen per-level record both TDCC sources (the open-data CSV and the
qryStock query page) return.
"""
import dataclasses
from decimal import Decimal

import pytest

from bawan.sources.tdcc.levels import ADJUSTMENT, TOTAL, LevelHolding


def test_level_constants():
    assert ADJUSTMENT == 16
    assert TOTAL == 17


def test_level_holding_field_order():
    assert [f.name for f in dataclasses.fields(LevelHolding)] == ["level", "people", "shares", "pct"]


def test_level_holding_is_positional_and_frozen():
    h = LevelHolding(1, 2459344, 287438824, Decimal("1.10"))
    assert (h.level, h.people, h.shares, h.pct) == (1, 2459344, 287438824, Decimal("1.10"))
    with pytest.raises(dataclasses.FrozenInstanceError):
        h.level = 2


def test_level_holding_keeps_published_digits():
    h = LevelHolding(17, 3007088, 25932370067, Decimal("100.00"))
    assert isinstance(h.pct, Decimal)
    assert str(h.pct) == "100.00"
