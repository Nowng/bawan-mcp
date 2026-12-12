from datetime import datetime, timezone, timedelta
from bawan.platform.date_helper import taipei_today


def test_taipei_today_is_midnight_at_utc_plus_8():
    now = taipei_today()
    assert now.utcoffset() == timedelta(hours=8)
    assert (now.hour, now.minute, now.second) == (0, 0, 0)