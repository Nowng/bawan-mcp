"""Tests for the TWSE trading calendar and the trading-day duck seam.

Replaces maverick's ``test_history_calendars.py`` (which covered the
pandas_market_calendars/XNAS-based calendar). Bawan's calendar is the TWSE
``holidaySchedule`` API, so these tests use the offline 2027 fixture payload
(``fixtures/holiday_schedule_2027.json``, live-probed 2026-12-18) and fake
clients — NEVER the live API.

Validated classification rule (row-by-row against all 29 fixture rows):
a row is a CLOSURE iff (Name contains 無交易 or 休市) OR (Description
contains 放假 or 補假), AND Name does NOT contain 開始交易 or 最後交易.
Informational rows like 農曆春節前最後交易日 are TRADING days; weekend-dated
closure rows are harmless no-ops.
"""

import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from bawan.market_data.trading_calendar import (
    MARKET_TIMEZONE,
    TWSETradingCalendar,
    _is_closure,
    _roc_to_date,
    _to_plain_date,
    _trading_days,
)

FIXTURE = Path(__file__).parent / "fixtures" / "holiday_schedule_2027.json"

# The 26 closure dates produced by the validated rule over the 29 fixture
# rows (2027: 242 trading days of 251 weekdays... 26 closures, some falling
# on weekends as harmless no-ops).
EXPECTED_CLOSURES_2027 = {
    date(2027, 1, 1),
    date(2027, 2, 2),
    date(2027, 2, 3),
    date(2027, 2, 4),
    date(2027, 2, 5),
    date(2027, 2, 6),
    date(2027, 2, 7),
    date(2027, 2, 8),
    date(2027, 2, 9),
    date(2027, 2, 10),
    date(2027, 2, 28),
    date(2027, 3, 1),
    date(2027, 4, 4),
    date(2027, 4, 5),
    date(2027, 4, 6),
    date(2027, 4, 30),
    date(2027, 5, 1),
    date(2027, 6, 9),
    date(2027, 9, 15),
    date(2027, 9, 28),
    date(2027, 10, 10),
    date(2027, 10, 11),
    date(2027, 10, 25),
    date(2027, 12, 24),
    date(2027, 12, 25),
    date(2027, 12, 31),
}


@pytest.fixture
def rows_2027():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class FakeClient:
    """Serves the offline 2027 fixture; records which years were fetched."""

    def __init__(self, rows=None, fail_years=()):
        self._rows = rows if rows is not None else json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.calls: list[str] = []
        self.fail_years = set(fail_years)

    def fetch_data(self, endpoint, timeout=None):
        self.calls.append(endpoint)
        year = int(endpoint.split("date=")[1][:4])
        if year in self.fail_years:
            raise ConnectionError(f"twse holidaySchedule {year} unreachable")
        return [row for row in self._rows if _roc_to_date(row["Date"]).year == year]


def test_roc_to_date():
    assert _roc_to_date("1160101") == date(2027, 1, 1)
    assert _roc_to_date("1151231") == date(2026, 12, 31)
    with pytest.raises(ValueError):
        _roc_to_date("116")


def test_is_closure_rule(rows_2027):
    by_name = {row["Name"]: row for row in rows_2027}
    # Informational trading rows are NOT closures (開始交易/最後交易 markers).
    assert not _is_closure(by_name["國曆新年開始交易日"])
    assert not _is_closure(by_name["農曆春節前最後交易日"])
    assert not _is_closure(by_name["農曆春節後開始交易日"])
    # Name-based closures.
    assert _is_closure(by_name["市場無交易，僅辦理結算交割作業。"])
    # Description-based closures (放假/補假).
    assert _is_closure(by_name["中華民國開國紀念日"])
    assert _is_closure(by_name["和平紀念日"])
    # Plain rows with neither marker are not closures.
    plain = {"Name": "一般交易日", "Description": ""}
    assert not _is_closure(plain)
    # Every fixture row classifies consistently with the expected set.
    classified = {_roc_to_date(row["Date"]) for row in rows_2027 if _is_closure(row)}
    assert classified == EXPECTED_CLOSURES_2027


def test_trading_calendar_full_year(rows_2027):
    client = FakeClient(rows_2027)
    calendar = TWSETradingCalendar(client)
    frame = calendar.schedule(date(2027, 1, 1), date(2027, 12, 31))
    days = [_to_plain_date(value) for value in frame.index]
    assert days == sorted(days)
    weekdays = {
        stamp.date() for stamp in pd.date_range(date(2027, 1, 1), date(2027, 12, 31), freq="B")
    }
    assert set(days) == weekdays - EXPECTED_CLOSURES_2027
    assert len(days) == 242
    # Closure rows landing on weekends never appear (no-ops).
    assert date(2027, 2, 6) not in days  # Saturday Spring Festival row
    # Informational trading rows DO appear.
    assert date(2027, 1, 4) in days  # 國曆新年開始交易日
    assert date(2027, 2, 1) in days  # 農曆春節前最後交易日
    assert date(2027, 2, 11) in days  # 農曆春節後開始交易日
    # Index is tz-aware in the market timezone.
    assert str(frame.index.tz) == "Asia/Taipei"
    # One fetch per year, cached across calls.
    assert client.calls == ["/holidaySchedule/holidaySchedule?date=20270101"]
    calendar.schedule(date(2027, 6, 1), date(2027, 6, 30))
    assert len(client.calls) == 1


def test_trading_calendar_cross_year_fetches_each_year_once():
    client = FakeClient(rows=[])
    calendar = TWSETradingCalendar(client)
    calendar.schedule(date(2026, 12, 30), date(2027, 1, 4))
    calendar.schedule(date(2027, 1, 1), date(2027, 1, 4))
    assert sorted(client.calls) == [
        "/holidaySchedule/holidaySchedule?date=20260101",
        "/holidaySchedule/holidaySchedule?date=20270101",
    ]


def test_trading_calendar_raises_loudly_on_api_failure():
    client = FakeClient(fail_years={2027})
    calendar = TWSETradingCalendar(client)
    # No silent business-day fallback: the failure must propagate.
    with pytest.raises(ConnectionError, match="unreachable"):
        calendar.schedule(date(2027, 1, 1), date(2027, 1, 4))


def test_trading_calendar_default_client_is_twse():
    # With client=None the calendar resolves TWSEAPIClient.get_instance()
    # lazily; constructing must not touch the network.
    calendar = TWSETradingCalendar()
    assert calendar._client is None
    assert calendar.tz is MARKET_TIMEZONE


def test_to_plain_date_normalizes_all_shapes():
    assert _to_plain_date(pd.Timestamp("2026-07-13")) == date(2026, 7, 13)
    assert _to_plain_date(pd.Timestamp("2026-07-13 09:00", tz="UTC")) == date(2026, 7, 13)
    assert _to_plain_date(date(2026, 7, 13)) == date(2026, 7, 13)


def test_trading_days_accepts_schedule_object_and_callable():
    class ObjectCalendar:
        def schedule(self, *, start_date, end_date):
            return pd.DataFrame(
                index=pd.to_datetime([start_date, end_date]).tz_localize(MARKET_TIMEZONE)
            )

    assert _trading_days(date(2026, 7, 13), date(2026, 7, 14), ObjectCalendar()) == [
        date(2026, 7, 13),
        date(2026, 7, 14),
    ]

    assert _trading_days(date(2026, 7, 13), date(2026, 7, 17), lambda start, end: [start, end]) == [
        date(2026, 7, 13),
        date(2026, 7, 17),
    ]


def test_trading_days_deduplicates_and_sorts():
    def calendar(start, end):
        return [end, start, start]

    assert _trading_days(date(2026, 7, 13), date(2026, 7, 14), calendar) == [
        date(2026, 7, 13),
        date(2026, 7, 14),
    ]
