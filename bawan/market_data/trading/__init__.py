"""Trading tool group.

Ported from ``TWSEMCPServer/tools/trading/`` (P2a Task D9, nodes
``bawan.marketdata.trading_market`` / ``bawan.marketdata.warrants``). The group
delegates to the ``market`` and ``warrants`` modules, which register the
twse-tagged trading tools onto the shared registrar.
"""

from typing import TYPE_CHECKING, Optional

from . import market, warrants

if TYPE_CHECKING:  # pragma: no cover - typing only
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the trading tools (market + warrants) with the MCP instance."""
    market.register_tools(registrar, client)
    warrants.register_tools(registrar, client)
