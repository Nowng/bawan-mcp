"""Unit tests for the number-parsing helpers (bawan/platform/parse.py).

Faithful port of TWSEMCPServer/utils/parse.py: "numbers as the exchanges print them" — strip
thousands separators, keep the printed digits, None for '--'/''/'N/A'/malformed.
"""
from decimal import Decimal

from bawan.platform.parse import decimal_or_none, float_or_none, int_or_none

# --- decimal_or_none -----------------------------------------------------------------

def test_decimal_or_none_keeps_printed_digits():
    assert decimal_or_none("2,440.00") == Decimal("2440.00")
    # the printed digits are kept, not normalized ("2440.00" stays two decimals)
    assert str(decimal_or_none("2,440.00")) == "2440.00"


def test_decimal_or_none_returns_none_for_missing_or_malformed():
    assert decimal_or_none("--") is None
    assert decimal_or_none("-") is None
    assert decimal_or_none("") is None
    assert decimal_or_none("N/A") is None
    assert decimal_or_none(None) is None
    assert decimal_or_none("abc") is None
    assert decimal_or_none("12.3.4") is None


# --- int_or_none ---------------------------------------------------------------------

def test_int_or_none_strips_separators():
    assert int_or_none("31,855,287") == 31855287
    assert int_or_none("65,271") == 65271


def test_int_or_none_rejects_non_whole_numbers():
    assert int_or_none("3.5") is None
    assert int_or_none("14.5%") is None
    assert int_or_none("abc") is None
    assert int_or_none("--") is None
    assert int_or_none("") is None
    assert int_or_none(None) is None


# --- float_or_none --------------------------------------------------------------------

def test_float_or_none_strips_separators_and_percent():
    assert float_or_none("2,440.00") == 2440.0
    assert float_or_none("14.5%") == 14.5  # the percentage as printed
    assert float_or_none("106.64") == 106.64
    assert float_or_none(Decimal("2480.00")) == 2480.0  # as float(Decimal) gives it


def test_float_or_none_returns_none_for_missing():
    assert float_or_none("--") is None
    assert float_or_none("-") is None
    assert float_or_none("") is None
    assert float_or_none("N/A") is None
    assert float_or_none(None) is None
    assert float_or_none("abc") is None
