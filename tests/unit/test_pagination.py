import pytest

from bawan.platform.errors import InvalidArgument
from bawan.platform.pagination import Page


def test_page_rejects_limit_below_one():
    with pytest.raises(InvalidArgument, match="limit 必須介於"):
        Page(limit=0)


def test_page_rejects_offset_negative():
    with pytest.raises(InvalidArgument, match="offset 不可為負數"):
        Page(limit=10, offset=-1)


def test_page_take_slices_rows():
    paged = Page(limit=2).take(list(range(5)))
    assert paged.rows == [0, 1]
    assert paged.total == 5


def test_page_past_end_when_offset_skips_all():
    paged = Page(limit=10, offset=99).take([1, 2, 3])
    assert paged.past_end
    assert "已超出範圍" in paged.out_of_range("股票")
