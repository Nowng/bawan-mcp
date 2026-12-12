"""Tests for the P2a date-helper extensions (ROC/AD conversion). Task A2.

Reference: TWSEMCPServer/utils/date_helper.py (faithful port). P1's ``taipei_today``
is untouched; these add the ROC-calendar helpers the P2 data adapters consume
(stock-monthly-yearly-history, taiex-index-history, most OTC tools).

Convention (matching P1 validation.py): 民國 year ≤ 200 → +1911.
"""

from datetime import date

from bawan.platform.date_helper import (
    ad_to_roc,
    parse_roc_date,
    roc_date,
    roc_day,
    roc_to_ad,
    roc_year_of,
    slash_date,
)


def test_roc_year_of() -> None:
    assert roc_year_of("20260930") == 115
    assert roc_year_of("20001231") == 89  # edge: AD 2000 → ROC 89


def test_roc_date_separated_and_compact() -> None:
    # separated form (MOPS 發言日期): "115/09/30"
    assert roc_date("20260930") == "115/09/30"
    # compact form (MOPS t35sc09 / TWSE news list) pads the ROC year to 3 digits
    assert roc_date("20101231", sep="") == "0991231"  # 2010 → ROC 99 → "099" + "1231"
    # separated form does not pad the year
    assert roc_date("20101231") == "99/12/31"


def test_roc_day_right_aligns_to_nine() -> None:
    # date(2005,1,3) → ROC 94 → "94/01/03" is 8 chars → left-padded to 9
    assert roc_day(date(2005, 1, 3)) == " 94/01/03"
    # 2025 → ROC 114 → "114/01/02" already 9 chars, no padding
    assert roc_day(date(2025, 1, 2)) == "114/01/02"


def test_slash_date() -> None:
    assert slash_date("20260930") == "2026/09/30"
    assert slash_date("20001231") == "2000/12/31"


def test_parse_roc_date() -> None:
    assert parse_roc_date("115/09/01") == date(2026, 9, 1)
    assert parse_roc_date("115年09月01日") == date(2026, 9, 1)
    assert parse_roc_date("114/01/02") == date(2025, 1, 2)


def test_parse_roc_date_invalid_returns_none() -> None:
    assert parse_roc_date("not a date") is None
    assert parse_roc_date("") is None
    assert parse_roc_date("9999/99/99") is None  # month/day out of range → None


def test_roc_to_ad_forms_and_roundtrip() -> None:
    assert roc_to_ad("114/01/02") == "2025-01-02"
    assert roc_to_ad("1140102") == "2025-01-02"  # compact 7-digit (YYYMMDD)
    # round-trip: ad_to_roc(roc_to_ad(x)) recovers the ROC separated form
    assert ad_to_roc(roc_to_ad("114/01/02")) == "114/01/02"


def test_ad_to_roc_forms() -> None:
    assert ad_to_roc("2025-01-02") == "114/01/02"
    assert ad_to_roc("20250102") == "114/01/02"  # compact 8-digit AD
    assert ad_to_roc("2000-01-01") == "89/01/01"  # year boundary


def test_roc_le_200_convention() -> None:
    # 民國 year ≤ 200 → +1911 (P1 validation.py ROC convention)
    assert roc_to_ad("200/01/01") == "2111-01-01"
