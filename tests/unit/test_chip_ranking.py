"""Unit tests for the chips ranking helper (bawan/chips/ranking.py).

Faithful port of TWSEMCPServer/utils/institutional.py — renamed ranking.py per ruling R2 (the
module docstring notes the rename). Covers rank()'s buy/sell/abs ordering with zero rows excluded
on every side, yi()'s NT$→億 two-decimal formatting, and week_start()'s Monday anchor.
"""
from datetime import datetime

from bawan.chips.ranking import rank, week_start, yi

_ROWS = [("a", 10), ("b", 30), ("c", -5), ("d", 0), ("e", -40)]
def _value(r):
    return r[1]


def test_rank_buy_side_largest_net_buy_first():
    assert [r[0] for r in rank(_ROWS, _value, "buy")] == ["b", "a"]


def test_rank_sell_side_largest_net_sell_first():
    # Ascending: the most negative net sells first; sellers only.
    assert [r[0] for r in rank(_ROWS, _value, "sell")] == ["e", "c"]


def test_rank_abs_largest_magnitude_first():
    assert [r[0] for r in rank(_ROWS, _value, "abs")] == ["e", "b", "a", "c"]


def test_zero_rows_excluded_on_every_side():
    assert "d" not in [r[0] for r in rank(_ROWS, _value, "buy")]
    assert "d" not in [r[0] for r in rank(_ROWS, _value, "sell")]
    assert "d" not in [r[0] for r in rank(_ROWS, _value, "abs")]


def test_rank_empty_input_is_empty_on_every_side():
    for side in ("buy", "sell", "abs"):
        assert rank([], _value, side) == []


def test_yi_formats_yuan_to_two_decimals_with_grouping():
    assert yi("-68,513,664,272") == "-685.14 億"   # the reference docstring's own example
    assert yi(-68513664272) == "-685.14 億"        # int passthrough
    assert yi(123456789) == "1.23 億"
    assert yi(1234567890) == "12.35 億"
    assert yi(123456789012) == "1,234.57 億"       # thousands separator in the 億 figure


def test_yi_missing_values_are_zero():
    assert yi(None) == "0.00 億"
    assert yi("") == "0.00 億"
    assert yi("--") == "0.00 億"


def test_week_start_is_monday_and_keeps_the_time():
    assert week_start(datetime(2026, 10, 14, 23, 59)) == datetime(2026, 10, 12, 23, 59)  # Wed → Mon
    assert week_start(datetime(2026, 10, 12)) == datetime(2026, 10, 12)                  # Mon is its own start
    assert week_start(datetime(2026, 10, 11)) == datetime(2026, 10, 5)                   # Sunday → the Monday before
    assert week_start(datetime(2026, 10, 11)).weekday() == 0
