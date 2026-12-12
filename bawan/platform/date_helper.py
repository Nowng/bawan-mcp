"""Date helper: today's date in the Taipei timezone (the server may run elsewhere).

bawan timestamps are Taipei-local (UTC+8). Only ``taipei_today`` lands in P1; the
ROC-conversion helpers (``roc_date`` etc.) arrive with the P2 data adapters that
consume them.

Provenance: ported from TWSEMCPServer ``utils/date_helper.py``. See spec
``bawan.platform.date-helper``.
"""

from datetime import datetime, timedelta, timezone

_TAIPEI = timezone(timedelta(hours=8))


def taipei_today() -> datetime:
    """Today's date in Taipei (UTC+8), normalized to midnight.

    The server may run in another timezone; bawan timestamps are Taipei-local.
    """
    return datetime.now(_TAIPEI).replace(hour=0, minute=0, second=0, microsecond=0)