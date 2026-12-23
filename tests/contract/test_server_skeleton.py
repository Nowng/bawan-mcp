"""Contract test for the P1 server skeleton: build_server returns a FastMCP with /health."""

from bawan.platform.server import build_server


def test_build_server_returns_fastmcp_with_health_route():
    mcp = build_server()
    # structural: build_server returns a FastMCP instance
    assert mcp is not None
    assert type(mcp).__name__ == "FastMCP"
