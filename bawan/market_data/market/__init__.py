"""Market tool group.

D4 lands the market tools: simple wrappers (foreign investment, dividend schedule, ETF ranking,
bond redemption / holiday schedule), market indices history and real-time trading statistics.
"""

from typing import TYPE_CHECKING, Optional

from . import broker, indices, simple, statistics, valuation_river

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(
    registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None
) -> None:
    """Register the market group's MCP tools (D4: simple + indices + statistics; KF-D: broker)."""
    simple.register_tools(registrar, client)
    indices.register_tools(registrar, client)
    statistics.register_tools(registrar, client)
    broker.register_tools(registrar, client)
    valuation_river.register_tools(registrar, client)
