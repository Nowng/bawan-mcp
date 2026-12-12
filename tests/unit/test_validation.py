import pytest
from pydantic import TypeAdapter, ValidationError
from fastmcp.exceptions import ToolError
from bawan.platform.validation import describe, describe_date_mismatch
from bawan.platform.params import RequiredTradingDate


def test_describe_date_mismatch_suggests_gregorian():
    msg = describe_date_mismatch("date", "1150101")
    assert "日期" in msg


def test_pydantic_error_for_bad_date_becomes_chinese():
    ta = TypeAdapter(RequiredTradingDate)
    with pytest.raises(ValidationError) as ei:
        ta.validate_python("20261301")
    # the middleware's describe() turns each error into a Chinese sentence
    assert any("日期不存在" in describe(e) or "日期" in describe(e) for e in ei.value.errors())