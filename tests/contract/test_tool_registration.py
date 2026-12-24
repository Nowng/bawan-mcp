"""Contract tests for the tool registry (offline: no MCP server, no live API)."""

import pytest

from bawan.platform.registry import SOURCE_TAGS, SOURCES, enabled_sources, source_tags


def test_sources_has_the_twelve_known_endpoints():
    # 8 original exchange/agency sources + 3 twei-merge macro feeds (moi/mof/fsc;
    # stock/bawan/2026-12-17-bawan-twei-merge-plan.md — 7 official twei feeds mapped)
    # + 1 yahoo (Yahoo Finance 第三方彙總法人預估，bawan.analyst 網域).
    assert set(SOURCES) == {
        "twse",
        "tpex",
        "taifex",
        "mops",
        "tdcc",
        "sitca",
        "ndc",
        "cbc",
        "moi",
        "mof",
        "fsc",
        "yahoo",
    }


def test_enabled_sources_defaults_to_all():
    assert enabled_sources() == frozenset(SOURCES)


def test_enabled_sources_rejects_unknown():
    with pytest.raises(ValueError):
        enabled_sources(include="bogus")


def test_enabled_sources_empty_exclusion_raises():
    with pytest.raises(ValueError, match="every data source is excluded"):
        enabled_sources(exclude=",".join(SOURCES))


def test_source_tags_longest_prefix():
    tags = source_tags("bawan.market_data.twse")
    assert isinstance(tags, frozenset)
    # twei-merge domain: its own entry wins over no-prefix; market_data.macro keeps
    # the market_data tags (longest prefix, not bawan.macro).
    assert source_tags("bawan.macro") == frozenset({"cbc", "ndc", "moi", "mof", "fsc"})
    assert source_tags("bawan.market_data.macro") == SOURCE_TAGS["bawan.market_data"]
