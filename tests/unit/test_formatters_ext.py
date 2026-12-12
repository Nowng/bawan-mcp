"""Unit tests for the A3 formatter extensions (bawan/platform/formatters.py).

Faithful port of the 9 helpers TWSEMCPServer/utils/formatters.py adds beyond the P1 set
(format_multiple_records, is_empty_or_na, has_meaningful_data, filter_meaningful_fields,
format_meaningful_fields_only, printed, plain, truncate, create_simple_list_formatter).
The P1 helpers (format_properties_with_values_multiline, format_list_response, cap_rows)
are already covered by tests/unit/test_formatters.py and are untouched here.
"""
from decimal import Decimal

from bawan.platform.formatters import (
    create_simple_list_formatter,
    filter_meaningful_fields,
    format_meaningful_fields_only,
    format_multiple_records,
    has_meaningful_data,
    is_empty_or_na,
    plain,
    printed,
    truncate,
)

SEP = "-" * 30


# --- format_multiple_records ----------------------------------------------------

def test_format_multiple_records_empty():
    assert format_multiple_records([]) == ""


def test_format_multiple_records_single():
    assert format_multiple_records([{"x": "1"}]) == f"x: 1\n{SEP}"


def test_format_multiple_records_multiple_with_separator():
    assert format_multiple_records([{"x": "1"}, {"y": "2"}], separator="|") == "x: 1\n|\ny: 2\n|"


# --- is_empty_or_na -------------------------------------------------------------

def test_is_empty_or_na_true_cases():
    for v in ["0.000", "0", "N/A", "", None]:
        assert is_empty_or_na(v) is True


def test_is_empty_or_na_false_cases():
    for v in ["5", "abc", "0.01", " N/A"]:
        assert is_empty_or_na(v) is False


# --- has_meaningful_data --------------------------------------------------------

def test_has_meaningful_data_any_field_true():
    assert has_meaningful_data({"a": "0", "b": "5"}, ["a", "b"]) is True


def test_has_meaningful_data_string_field_arg():
    assert has_meaningful_data({"a": "5"}, "a") is True
    assert has_meaningful_data({"a": "0"}, "a") is False


def test_has_meaningful_data_all_empty_false():
    assert has_meaningful_data({"a": "0", "b": "N/A"}, ["a", "b"]) is False


# --- filter_meaningful_fields ---------------------------------------------------

def test_filter_meaningful_fields_drops_empty_and_excluded():
    item = {"a": "0", "b": "5", "c": "N/A", "d": "keep", "e": "excl"}
    assert filter_meaningful_fields(item, exclude_fields=["e"]) == {"b": "5", "d": "keep"}


def test_filter_meaningful_fields_no_exclude():
    assert filter_meaningful_fields({"a": "0", "b": "5"}) == {"b": "5"}


# --- format_meaningful_fields_only ---------------------------------------------

def test_format_meaningful_fields_only():
    assert format_meaningful_fields_only({"a": "0", "b": "5"}) == "b: 5"


# --- printed --------------------------------------------------------------------

def test_printed_int_with_thousands():
    assert printed(31855287) == "31,855,287"


def test_printed_decimal_keeps_published_places():
    assert printed(Decimal("2440.00")) == "2,440.00"


def test_printed_none_is_blank():
    assert printed(None) == "--"
    assert printed(None, blank="") == ""


# --- plain ----------------------------------------------------------------------

def test_plain_decimal_keeps_every_decimal():
    assert plain(Decimal("83863.0")) == "83863.0"
    assert plain(Decimal("0.00000000")) == "0.00000000"


def test_plain_int_and_none():
    assert plain(62488) == "62488"
    assert plain(None) == "-"


# --- truncate -------------------------------------------------------------------

def test_truncate_long_appends_ellipsis():
    assert truncate("abcdefghij", 5) == "abcde..."


def test_truncate_short_unchanged():
    assert truncate("abc", 5) == "abc"


# --- create_simple_list_formatter ----------------------------------------------

def test_create_simple_list_formatter_with_extras():
    fmt = create_simple_list_formatter("券商名稱", "券商代號", "總人數")
    assert fmt({"券商名稱": "ABC", "券商代號": "001", "總人數": "100"}) == "- ABC (001): 總人數 100\n"


def test_create_simple_list_formatter_without_extras():
    fmt = create_simple_list_formatter("名稱", "代號")
    assert fmt({"名稱": "台積電", "代號": "2330"}) == "- 台積電 (2330)\n"
