import pytest

from bawan.macro.normalize import is_missing, parse_date, parse_number


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("112/01/15", "2023-01-15"),
        ("112/1/5", "2023-01-05"),
        ("2013-01", "2013-01-01"),
        ("2013-01-15", "2013-01-15"),
        ("112年1月15日", "2023-01-15"),
        ("112年3月", "2023-03-01"),
        ("09901", "2010-01-01"),  # roc yyyMM
        ("0990131", "2010-01-31"),  # roc yyyMMdd
        ("19930105", "1993-01-05"),  # western yyyyMMdd (cbc daily)
        ("1987M05", "1987-05-01"),  # cbc monthly period
        ("1987Q2", "1987-04-01"),  # cbc quarterly period
        ("1997Q4", "1997-10-01"),
        ("2004", "2004-01-01"),  # bare western year
        (" 2001", "2001-01-01"),  # leading space (cbc FL01_cn)
    ],
)
def test_parse_date(raw, expected):
    assert parse_date(raw) == expected


@pytest.mark.parametrize("raw", ["-", ".", "…", "", None, "  "])
def test_parse_date_missing(raw):
    assert parse_date(raw) is None
    assert is_missing(raw)


def test_parse_date_rejects_garbage():
    with pytest.raises(ValueError, match="unparseable date"):
        parse_date("not-a-date")


def test_western_year_not_shifted():
    assert parse_date("2050-06-01") == "2050-06-01"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("1,837", 1837.0), ("-42.5", -42.5), ("3,456,789.01", 3456789.01), ("0", 0.0)],
)
def test_parse_number(raw, expected):
    assert parse_number(raw) == expected


@pytest.mark.parametrize("raw", ["-", ".", "…", "", None])
def test_parse_number_missing(raw):
    assert parse_number(raw) is None


def test_parse_number_rejects_garbage():
    with pytest.raises(ValueError, match="unparseable number"):
        parse_number("12abc")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("4.25-4.50", 4.375), ("3.5 - 3.75", 3.625), ("2-3", 2.5)],
)
def test_parse_number_range_midpoint(raw, expected):
    assert parse_number(raw) == expected


def test_parse_number_negative_not_range():
    assert parse_number("-11,745") == -11745.0


@pytest.mark.parametrize("raw", ["abc-5", "5-", "-4-5"])
def test_parse_number_range_rejects_mixed(raw):
    with pytest.raises(ValueError, match="unparseable number"):
        parse_number(raw)
