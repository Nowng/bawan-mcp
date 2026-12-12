"""Task A1 — column normalization (ported from TWSEMCPServer/sources/columns.py).

Locate columns by the names an endpoint publishes, not by position, so a rename fails loudly
instead of shifting every value by one.
"""

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.columns import column_index, qualified_fields

# --- column_index -----------------------------------------------------------

def test_column_index_finds_named_columns():
    assert column_index(["a", "b", "c"], ["a", "c"], "test") == {"a": 0, "c": 2}


def test_column_index_is_position_independent():
    # Looking up by name survives a reorder: values map to their real positions.
    assert column_index(["b", "a"], ["a", "b"], "test") == {"a": 1, "b": 0}


def test_column_index_strips_whitespace():
    assert column_index(["  a  ", "b"], ["a"], "test") == {"a": 0}


def test_column_index_empty_required_is_empty_map():
    assert column_index(["a", "b"], [], "test") == {}


def test_column_index_missing_column_raises():
    with pytest.raises(UpstreamFormatError):
        column_index(["a", "b"], ["a", "z"], "test")


def test_column_index_none_fields_raises_when_required():
    with pytest.raises(UpstreamFormatError):
        column_index(None, ["a"], "test")


# --- qualified_fields -------------------------------------------------------

def test_qualified_fields_prefixes_titled_group():
    assert qualified_fields(["x", "y"], [{"title": "G", "span": 2}], "test") == ["G/x", "G/y"]


def test_qualified_fields_untitled_group_keeps_bare_name():
    assert qualified_fields(["x"], [{"title": "", "span": 1}], "test") == ["x"]


def test_qualified_fields_multiple_groups():
    groups = [{"title": "G1", "span": 1}, {"title": "", "span": 2}]
    assert qualified_fields(["a", "b", "c"], groups, "test") == ["G1/a", "b", "c"]


def test_qualified_fields_repeated_name_in_distinct_groups():
    # TWSE replies (e.g. TWT93U 前日餘額) repeat a field name across groups; the title disambiguates.
    groups = [{"title": "融券", "span": 1}, {"title": "前日餘額", "span": 1}]
    assert qualified_fields(["前日餘額", "前日餘額"], groups, "test") == ["融券/前日餘額", "前日餘額/前日餘額"]


def test_qualified_fields_span_mismatch_raises():
    with pytest.raises(UpstreamFormatError):
        qualified_fields(["a", "b"], [{"title": "G", "span": 1}], "test")
