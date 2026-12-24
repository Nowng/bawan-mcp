"""Contract tests for screening_run_custom (P2 roadmap Task 6).

Offline: FastMCP + ToolRegistrar registration, invalid-JSON and unknown-field
error payloads, and a live call against a configured stub service. No network,
no DB: the module-level service seam is monkeypatched.
"""

import json

import pytest
from fastmcp import Client, FastMCP

from bawan.platform.registry import ToolRegistrar
from bawan.screening import custom_service, tools

_BAD_FILTER_JSON = "{not json"
_UNKNOWN_FIELD_FILTER = json.dumps(
    {"all": [{"field": "pe_ratio", "op": ">", "threshold": 5}]}
)


@pytest.fixture
def registered_mcp():
    mcp = FastMCP("test")
    tools.register(ToolRegistrar(mcp))
    return mcp


async def test_screening_run_custom_is_registered(registered_mcp):
    names = {tool.name for tool in await registered_mcp.list_tools()}
    assert "screening_run_custom" in names


async def test_screening_run_custom_is_read_only(registered_mcp):
    tool = await registered_mcp.get_tool("screening_run_custom")
    assert tool.annotations is not None
    assert tool.annotations.read_only_hint is True


async def test_invalid_json_returns_error_payload(registered_mcp, monkeypatch):
    monkeypatch.setattr(custom_service, "_service", _StubCustomService())
    async with Client(registered_mcp) as client:
        result = await client.call_tool(
            "screening_run_custom", {"filter": _BAD_FILTER_JSON}
        )
    assert result.data["status"] == "error"
    assert result.data["error"]


async def test_unknown_field_returns_chinese_suggestion(registered_mcp, monkeypatch):
    monkeypatch.setattr(custom_service, "_service", _StubCustomService())
    async with Client(registered_mcp) as client:
        result = await client.call_tool(
            "screening_run_custom", {"filter": _UNKNOWN_FIELD_FILTER}
        )
    assert result.data["status"] == "error"
    assert "pe_ratio" in result.data["error"]


async def test_non_object_filter_returns_error_payload(registered_mcp, monkeypatch):
    monkeypatch.setattr(custom_service, "_service", _StubCustomService())
    async with Client(registered_mcp) as client:
        result = await client.call_tool(
            "screening_run_custom", {"filter": json.dumps([1, 2, 3])}
        )
    assert result.data["status"] == "error"
    assert "JSON" in result.data["error"] or "物件" in result.data["error"]


class _StubCustomService:
    """Delegates to the real module function so validation errors surface."""

    async def run_custom_screen(self, filter_json, symbols=None):
        from bawan.screening.custom_catalog import validate_condition_filter

        return {
            "status": "success",
            "filter_normalized": validate_condition_filter(filter_json),
            "universe_size": 0,
            "matched": 0,
            "results": [],
            "truncated": False,
            "data_notes": [],
        }


async def test_valid_filter_round_trips_through_registered_tool(
    registered_mcp, monkeypatch
):
    monkeypatch.setattr(custom_service, "_service", _StubCustomService())
    valid = json.dumps({"all": [{"field": "close", "op": ">", "threshold": 100}]})
    async with Client(registered_mcp) as client:
        result = await client.call_tool("screening_run_custom", {"filter": valid})
    assert result.data["status"] == "success"
    assert result.data["filter_normalized"] == {
        "all": [{"field": "close", "op": ">", "threshold": 100}]
    }
    assert result.data["matched"] == 0
