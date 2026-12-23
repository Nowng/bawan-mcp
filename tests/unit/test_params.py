from typing import get_args

import pytest

from bawan.chips.ranking import PERIODS, SIDES, SORT_LABELS, Investor, Period, Side
from bawan.platform.params import calendar_date


def test_calendar_date_accepts_valid():
    assert calendar_date("20260101") == "20260101"


def test_calendar_date_accepts_empty():
    assert calendar_date("") == ""


def test_calendar_date_rejects_nonexistent_day():
    with pytest.raises(ValueError, match="日期不存在"):
        calendar_date("20261301")  # month 13


def test_investor_literal_equals_sort_labels_keys():
    assert set(get_args(Investor)) == set(SORT_LABELS)


def test_side_literal_equals_sides_keys():
    assert set(get_args(Side)) == set(SIDES)


def test_period_literal_equals_periods_keys():
    assert set(get_args(Period)) == set(PERIODS)
