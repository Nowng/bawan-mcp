"""Technical (技術分析) tool domain (P2d): indicator analysis over adjusted price history.

Staged package (impl-map R9): Task A lands the foundation modules (types, config, the
list-based ``indicators`` ported from TWSEMCPServer, and the pandas-based
``frame_indicators`` ported from maverick-mcp). The tool modules (``price_tools``,
``ta_tools``), the ``PriceHistoryAdapter`` glue, and the real registration wiring land
in P2d Task C — until then :func:`register_tools` exists but registers nothing, so
``discover_tool_modules``/``register_all_tools`` keep working.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient
    from ..platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the technical tool group's MCP tools (tool modules land in P2d Task C)."""
    return
