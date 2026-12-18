"""Shared fixtures for the P1b price-history tests.

Offline only: no live TWSE/Yahoo API, no pandas_market_calendars. The tool-layer
tests inject fake services via ``configure()``; the autouse fixture resets the
module-level seam around every test so a configured service never leaks between
tests. (bawan has no market_data settings singleton to reset -- P3a precedent.)
"""

from collections.abc import Generator
from typing import Any

import pytest


@pytest.fixture(autouse=True)
def reset_price_history_tool_service() -> Generator[None, None, None]:
    """Reset the price-history tool layer's module-global service between tests."""
    from bawan.market_data.history import price_history

    previous: Any = price_history._service
    price_history._service = None
    yield
    price_history._service = previous
