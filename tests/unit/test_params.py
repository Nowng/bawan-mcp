import pytest
from bawan.platform.params import calendar_date


def test_calendar_date_accepts_valid():
    assert calendar_date("20260101") == "20260101"


def test_calendar_date_accepts_empty():
    assert calendar_date("") == ""


def test_calendar_date_rejects_nonexistent_day():
    with pytest.raises(ValueError, match="日期不存在"):
        calendar_date("20261301")  # month 13