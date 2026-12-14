"""Shared fixtures for `tests/screening/`.

Isolates each test from process-global state that persists across the
`maverick.platform.http` circuit-breaker registry, the cached
`maverick.screening.config` settings singleton, and the cached
`maverick.market_data.config` settings singleton -- the screening service
composes `MarketDataService`, whose settings are also process-global, so its
cache needs the same per-test reset as screening's own.
"""
# P3c port: verbatim from maverick-mcp/tests/screening/conftest.py
# (P3c prerequisite — no dedicated spec node; supports the
# bawan.screening.data / bawan.screening.screens tests).
# Import adaptations per bawan/p3c-porting-contract.md §1; all other lines identical.
# Justified deviation (P3a B2 / P3b D3 precedent): dropped the
# reset_market_data_settings import (ref :13) and its two fixture calls
# (ref :22, :26); bawan has no market_data settings singleton.

import pytest

from bawan.platform.http import reset_breakers
from bawan.screening.config import reset_screening_settings


@pytest.fixture(autouse=True)
def _reset_screening_process_state():
    reset_breakers()
    reset_screening_settings()
    yield
    reset_breakers()
    reset_screening_settings()
