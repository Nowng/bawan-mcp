"""Realtime tool group.

D10 lands the realtime quote tool (realtime-quote, over the B7 MIS client).
"""

from typing import TYPE_CHECKING, Optional

from . import stock_info

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(
    registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None
) -> None:
    """Register the realtime group's MCP tools (D10: realtime quote)."""
    stock_info.register_tools(registrar, client)
