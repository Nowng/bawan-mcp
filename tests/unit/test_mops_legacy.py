"""Unit tests for the MOPS legacy two-row-header helper (bawan/sources/mops/legacy.py).

Faithful port of TWSEMCPServer/sources/mops/legacy.py. Spec: bawan.marketdata.mops-legacy.
"""
import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.mops.legacy import UNEXPECTED_PAGE, two_row_header


def test_two_row_header_names_group_columns_group_over_sub():
    # t35sc09: 買回價格區間 spans two columns (最低 / 最高); 數量 is a simple column.
    top = ["買回價格區間", "數量"]
    sub = ["最低", "最高"]
    groups = {"買回價格區間": ("最低", "最高")}
    assert two_row_header(top, sub, groups, "t35sc09") == [
        "買回價格區間/最低",
        "買回價格區間/最高",
        "數量",
    ]


def test_two_row_header_simple_columns_keep_own_name():
    top = ["公司代號", "公司名稱"]
    sub = []
    groups = {}
    assert two_row_header(top, sub, groups, "t05st10") == ["公司代號", "公司名稱"]


def test_two_row_header_mixed_group_and_simple():
    top = ["代號", "買回價格區間", "數量"]
    sub = ["最低", "最高"]
    groups = {"買回價格區間": ("最低", "最高")}
    assert two_row_header(top, sub, groups, "t35sc09") == [
        "代號",
        "買回價格區間/最低",
        "買回價格區間/最高",
        "數量",
    ]


def test_two_row_header_changed_second_row_raises():
    top = ["買回價格區間", "數量"]
    sub = ["最高", "最低"]  # wrong order vs expected ["最低", "最高"]
    groups = {"買回價格區間": ("最低", "最高")}
    with pytest.raises(UpstreamFormatError) as exc:
        two_row_header(top, sub, groups, "t35sc09")
    assert "t35sc09" in str(exc.value)


def test_unexpected_page_message_present():
    assert isinstance(UNEXPECTED_PAGE, str) and UNEXPECTED_PAGE
