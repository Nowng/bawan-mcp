"""Shared fixtures for bawan contract tests (P2d Task A).

Resets the process-global technical settings singleton (the ``lru_cache``
in ``bawan.technical.config``) around every test, mirroring maverick-mcp's
``tests/technical/conftest.py`` (P2d contract §5). bawan's circuit breaker
(``bawan/platform/circuit_breaker.py``) keeps per-instance state with no
module-level registry, so it exposes no reset function — the technical
settings reset is the only per-test reset here. Autouse is harmless to
non-technical tests (cache resets only).
"""

import pytest

from bawan.technical.config import reset_technical_settings


@pytest.fixture(autouse=True)
def _reset_technical_process_state():
    reset_technical_settings()
    yield
    reset_technical_settings()
