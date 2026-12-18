"""TWSE trading calendar + the trading-day duck seam (Phase 1b).

Faithful port of the trading-day resolution seam from
`maverick-mcp/maverick/market_data/service.py` (`_to_plain_date`,
``MarketDataService._trading_days``), with maverick's pandas_market_calendars
exchange calendars replaced by TWSE's openapi ``holidaySchedule`` endpoint.

Classification rule (validated row-by-row against the full 2027 payload,
29 rows): a holidaySchedule row is a CLOSURE iff (Name contains 無交易 or 休市)
OR (Description contains 放假 or 補假), AND Name does NOT contain 開始交易 or
最後交易. Rows like 農曆春節前最後交易日 (Name contains 最後交易) are
informational TRADING days. Weekend-dated closure rows are harmless no-ops.

The API shape (live-probed 2026-12-18): ``GET /v1/holidaySchedule/
holidaySchedule?date=YYYYMMDD`` (Gregorian date of the year you want) returns
a list of dicts with keys ``Name``, ``Date``, ``Weekday``, ``Description``.
``Date`` is the ROC calendar in 7 digits: ``"1160101"`` = ROC year 116 =
2027-01-01 (``year = int(Date[:3]) + 1911``). ``Weekday`` is a Chinese
character (一..日) and is not used for classification.

Typhoon caveat: holidaySchedule carries no ad-hoc closure awareness, so an
unexpected market closure (e.g. a typhoon) yields Incomplete/missing
validation errors on the next refresh instead of being skipped silently.
maverick inherits the same limitation (pandas_market_calendars has no
ad-hoc awareness either); this port inherits it deliberately.

API failures raise loudly -- there is no silent business-day fallback, because
a wrong trading-day set poisons snapshot validation.
"""

from datetime import date, datetime
from typing import TYPE_CHECKING, Any, cast
from zoneinfo import ZoneInfo

import pandas as pd

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient

_CLOSURE_NAME_MARKERS = ("無交易", "休市")
_CLOSURE_DESCRIPTION_MARKERS = ("放假", "補假")
_TRADING_NAME_MARKERS = ("開始交易", "最後交易")
MARKET_TIMEZONE = ZoneInfo("Asia/Taipei")
_HOLIDAY_SCHEDULE_ENDPOINT = "/holidaySchedule/holidaySchedule"


def _roc_to_date(value: str) -> date:
    """ROC 7-digit calendar date (``"1160101"``) -> Gregorian ``date`` (2027-01-01)."""
    return date(int(value[:3]) + 1911, int(value[3:5]), int(value[5:7]))


def _is_closure(row: dict[str, Any]) -> bool:
    """Apply the validated classification rule to one holidaySchedule row."""
    name = str(row.get("Name") or "")
    description = str(row.get("Description") or "")
    if any(marker in name for marker in _TRADING_NAME_MARKERS):
        return False
    return any(marker in name for marker in _CLOSURE_NAME_MARKERS) or any(
        marker in description for marker in _CLOSURE_DESCRIPTION_MARKERS
    )


def _to_plain_date(value: Any) -> date:
    """Normalize a calendar-schedule index entry to a tz-naive ``date``."""
    if isinstance(value, pd.Timestamp):
        if value.tzinfo is not None:
            value = value.tz_localize(None)
        return value.date()
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    # A plain-callable calendar could hand back any date-like value; a real
    # NaT can't occur here (calendar schedules never contain one), so the
    # cast just resolves pandas' broader stub return type.
    return cast(date, pd.Timestamp(value).date())


def _trading_days(start: date, end: date, calendar: Any) -> list[date]:
    """Resolve exchange trading days in ``[start, end]`` via the chosen calendar.

    Accepts either an object exposing ``schedule(start_date, end_date) ->
    DataFrame`` (the real pandas-market-calendars shape, ``TWSETradingCalendar``,
    and its fakes) or a plain callable returning an iterable of trading days.
    """
    schedule_fn = getattr(calendar, "schedule", None)
    if schedule_fn is not None:
        schedule = schedule_fn(start_date=start, end_date=end)
        raw_days = list(schedule.index)
    else:
        raw_days = list(calendar(start, end))
    return sorted({_to_plain_date(day) for day in raw_days})


class TWSETradingCalendar:
    """Trading days = Mon-Fri minus TWSE holidaySchedule closure dates.

    Closures are fetched lazily per Gregorian year from
    ``GET /v1/holidaySchedule/holidaySchedule?date=YYYY0101`` and cached for
    the calendar instance's lifetime. ``tz`` is ``Asia/Taipei`` so the
    price-history service's provisional-session logic uses market-local dates.
    """

    tz = MARKET_TIMEZONE

    def __init__(self, client: "TWSEAPIClient | None" = None) -> None:
        self._client = client
        self._closures: dict[int, set[date]] = {}

    def _closures_for_year(self, year: int) -> set[date]:
        cached = self._closures.get(year)
        if cached is not None:
            return cached
        client = self._client
        if client is None:
            from bawan.platform.api_client import TWSEAPIClient

            client = self._client = TWSEAPIClient.get_instance()
        rows = client.fetch_data(f"{_HOLIDAY_SCHEDULE_ENDPOINT}?date={year}0101")
        closures = {
            _roc_to_date(str(row["Date"])) for row in rows if row.get("Date") and _is_closure(row)
        }
        self._closures[year] = closures
        return closures

    def schedule(self, start_date: date, end_date: date) -> pd.DataFrame:
        """mcal-shaped seam: a frame whose ``.index`` holds the trading days.

        Raises loudly on API failure (no silent business-day fallback).
        """
        closures: set[date] = set()
        for year in range(start_date.year, end_date.year + 1):
            closures |= self._closures_for_year(year)
        business = pd.date_range(start_date, end_date, freq="B", tz=MARKET_TIMEZONE)
        trading = [day for day in business if day.date() not in closures]
        return pd.DataFrame(index=pd.DatetimeIndex(trading, name="date"))
