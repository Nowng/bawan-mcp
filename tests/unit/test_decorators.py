import pytest
from fastmcp.exceptions import ToolError

from bawan.platform.decorators import handle_api_errors
from bawan.platform.errors import InvalidArgument


@handle_api_errors()
def bad():
    raise InvalidArgument("參數錯誤")


@handle_api_errors()
def boom():
    raise RuntimeError("upstream down")


def test_invalid_argument_maps_to_tool_error_without_prefix():
    with pytest.raises(ToolError) as ei:
        bad()
    assert "參數錯誤" in str(ei.value)
    assert "查詢失敗" not in str(ei.value)


def test_other_exception_maps_to_query_failed():
    with pytest.raises(ToolError) as ei:
        boom()
    assert "查詢失敗" in str(ei.value)
