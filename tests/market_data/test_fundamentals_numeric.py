"""Pure-function tests for ``bawan.market_data.services.fundamentals_numeric`` (P2 Task 2).

No client, no service, no mock: ``to_float`` is a string→number parser for the MOPS
financial-statement value cells (千分位、負號括號、占位字串).
"""

from bawan.market_data.services.fundamentals_numeric import to_float


class TestToFloat:
    def test_plain_number(self):
        assert to_float("1234.5") == 1234.5

    def test_thousands_separator(self):
        assert to_float("1,234.5") == 1234.5

    def test_parenthesized_negative(self):
        assert to_float("(1,234)") == -1234.0

    def test_minus_sign(self):
        assert to_float("-12.3") == -12.3

    def test_percent_suffix_ignored(self):
        assert to_float("33.5%") == 33.5

    def test_unit_suffix_stripped(self):
        assert to_float("12.5元") == 12.5
        assert to_float("1,000千元") == 1000.0

    def test_whitespace_tolerated(self):
        assert to_float("  1,234.5  ") == 1234.5

    def test_dash_placeholder(self):
        assert to_float("-") is None

    def test_empty_string(self):
        assert to_float("") is None
        assert to_float("   ") is None

    def test_reserved_text(self):
        assert to_float("保留") is None
        assert to_float("未分類") is None
        assert to_float("適用－所有公司＃") is None

    def test_none(self):
        assert to_float(None) is None

    def test_numeric_passthrough(self):
        assert to_float(12) == 12.0
        assert to_float(12.5) == 12.5

    def test_garbage(self):
        assert to_float("abc") is None
        assert to_float("1.2.3") is None

    def test_zero(self):
        assert to_float("0") == 0.0
