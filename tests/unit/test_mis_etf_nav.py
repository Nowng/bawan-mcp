"""Offline tests for bawan/sources/mis/etf_nav.py — MIS ETF daily-NAV client.

Spec: bawan.marketdata.etf-daily-nav.
Faithful port of TWSEMCPServer/tools/etf/daily_nav.py (parse_all_etf layer only;
ranking/formatting belongs to the tool layer).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from bawan.sources.mis.etf_nav import (
    CACHE_TTL,
    MIS_ALL_ETF_URL,
    EtfNav,
    fetch_etf_nav,
    parse_all_etf,
)


def _fixture(name: str) -> dict:
    return json.loads(
        (Path(__file__).parent.parent / "fixtures" / "mis" / name).read_text(encoding="utf-8")
    )


class _StubClient:
    def __init__(self, resp):
        self._resp = resp
        self.json_calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.json_calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        return self._resp


def _by_code(rows):
    return {r.code: r for r in rows}


def test_parse_all_etf_count():
    rows = parse_all_etf(_fixture("all_etf.json"))
    assert len(rows) == 3  # placeholder a="" skipped
    assert set(_by_code(rows)) == {"0050", "00878", "00679B"}


def test_0050_fields():
    r = _by_code(parse_all_etf(_fixture("all_etf.json")))["0050"]
    assert r.name == "元大台灣50"
    assert r.units == pytest.approx(1234567.0)
    assert r.change == pytest.approx(1000.0)
    assert r.price == pytest.approx(120.5)
    assert r.est_nav == pytest.approx(120.3)
    assert r.premium == pytest.approx(0.17)
    assert r.prior_nav == pytest.approx(120.1)
    assert r.prior_nav_text == "120.1"
    assert r.date == "20261001"
    assert r.time == "13:30"
    # scale = units * nav, nav = prior_nav (120.1) since it is published
    assert r.scale == pytest.approx(1234567.0 * 120.1)


def test_00878_prior_nav_unpublished():
    r = _by_code(parse_all_etf(_fixture("all_etf.json")))["00878"]
    assert r.name == "國泰永續高股息"
    assert r.prior_nav is None  # h="未結出" → float_or_none → None
    assert r.prior_nav_text == "未結出"
    assert r.est_nav == pytest.approx(15.1)
    assert r.change == pytest.approx(-500.0)
    # nav falls back to est_nav (15.1) when prior_nav is unpublished
    assert r.scale == pytest.approx(500000.0 * 15.1)


def test_00679B_no_change():
    r = _by_code(parse_all_etf(_fixture("all_etf.json")))["00679B"]
    assert r.name == "元大中國債"
    assert r.change is None  # no "d" field in the fixture
    assert r.units == pytest.approx(100000.0)
    assert r.price == pytest.approx(20.0)
    assert r.prior_nav == pytest.approx(19.8)
    assert r.est_nav == pytest.approx(19.9)
    # scale uses prior_nav (19.8), not est_nav
    assert r.scale == pytest.approx(100000.0 * 19.8)


def test_placeholder_skipped():
    rows = parse_all_etf(_fixture("all_etf.json"))
    assert all(r.code for r in rows)  # no empty code (placeholder dropped)


def test_fetch_etf_nav_uses_cache_ttl():
    client = _StubClient(_fixture("all_etf.json"))
    rows = fetch_etf_nav(client)
    assert len(rows) == 3
    call = client.json_calls[0]
    assert call["url"] == MIS_ALL_ETF_URL
    assert call["cache_ttl"] == CACHE_TTL == 30