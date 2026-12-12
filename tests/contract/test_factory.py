"""Contract tests for the tool factory (company + list tool builders)."""

import json

import pytest
from fastmcp import FastMCP

from bawan.platform.factory import CompanyToolSpec, ListToolSpec, create_company_tool
from tests.helpers import scripted_server


def test_company_tool_returns_message_when_empty():
    body = json.dumps([{"公司代號": "2317"}]).encode()
    with scripted_server((200, body, "application/json")) as (base, _srv):
        from bawan.platform.api_client import TWSEAPIClient

        client = TWSEAPIClient(base_url=base, user_agent="test")
        mcp = FastMCP("t")
        spec = CompanyToolSpec(endpoint="/companies", name="get_co", description="d", empty_data_type="公司")
        fn = create_company_tool(mcp, spec, client=client)
        out = fn("9999")  # no matching code
        assert out.startswith("查無")


def test_list_tool_description_includes_filter_hint():
    spec = ListToolSpec(
        endpoint="/x", name="list_x", summary="s", label="股票",
        empty_data_type="股票", formatter=None, filter_field="名稱",
    )
    assert "名稱關鍵字" in spec.description