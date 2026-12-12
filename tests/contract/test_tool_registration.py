"""Contract tests for the tool registry (offline: no MCP server, no live API)."""

import pytest

from bawan.platform.registry import SOURCES, enabled_sources, source_tags


def test_sources_has_the_eight_official_endpoints():
    assert set(SOURCES) == {"twse", "tpex", "taifex", "mops", "tdcc", "sitca", "ndc", "cbc"}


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