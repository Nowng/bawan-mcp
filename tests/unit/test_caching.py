"""Unit tests for the source cache TTL helpers (bawan/sources/caching.py).

Faithful port of TWSEMCPServer/sources/caching.py. ``taipei_today`` is monkeypatched so the
current/past/latest decisions are deterministic offline.
"""
from datetime import datetime

import bawan.sources.caching as caching


def _patch_today(monkeypatch, year, month, day=12):
    monkeypatch.setattr(caching, "taipei_today", lambda: datetime(year, month, day))


def test_ttl_constants():
    assert caching.PAST_MONTH_CACHE_TTL == 3600
    assert caching.CURRENT_MONTH_CACHE_TTL == 120
    assert caching.PAST_DAY_CACHE_TTL == 3600
    assert caching.LATEST_DAY_CACHE_TTL == 600


# --- month_cache_ttl ------------------------------------------------------------------

def test_month_cache_ttl_current_month_is_short(monkeypatch):
    _patch_today(monkeypatch, 2026, 12)
    assert caching.month_cache_ttl(2026, 12) == 120


def test_month_cache_ttl_past_month_is_long(monkeypatch):
    _patch_today(monkeypatch, 2026, 12)
    assert caching.month_cache_ttl(2026, 11) == 3600
    assert caching.month_cache_ttl(2025, 12) == 3600


def test_month_cache_ttl_future_month_counts_as_past(monkeypatch):
    # reference quirk kept: only (year, month) == today gets the short TTL
    _patch_today(monkeypatch, 2026, 12)
    assert caching.month_cache_ttl(2027, 1) == 3600


# --- year_cache_ttl -------------------------------------------------------------------

def test_year_cache_ttl_current_year_is_short(monkeypatch):
    _patch_today(monkeypatch, 2026, 12)
    assert caching.year_cache_ttl(2026) == 120


def test_year_cache_ttl_past_year_is_long(monkeypatch):
    _patch_today(monkeypatch, 2026, 12)
    assert caching.year_cache_ttl(2025) == 3600


# --- day_cache_ttl --------------------------------------------------------------------

def test_day_cache_ttl_latest_bucket(monkeypatch):
    _patch_today(monkeypatch, 2026, 12, 12)
    assert caching.day_cache_ttl("") == 600  # "" means the latest day
    assert caching.day_cache_ttl("20261212") == 600  # today itself
    assert caching.day_cache_ttl("20261213") == 600  # any date >= today


def test_day_cache_ttl_past_day_is_long(monkeypatch):
    _patch_today(monkeypatch, 2026, 12, 12)
    assert caching.day_cache_ttl("20261211") == 3600
    assert caching.day_cache_ttl("20250103") == 3600
