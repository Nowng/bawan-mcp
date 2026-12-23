"""OTC (over-the-counter) tool group.

D5 lands the TPEx (櫃買中心) website/openapi tools: market index, odd-lot trading, trading
warning/disposal, whole-market daily close, ex-rights/dividend results, valuation ratios &
foreign shareholding, and individual-stock monthly history.
"""

from typing import TYPE_CHECKING, Optional

from . import (
    daily_close,
    exright,
    history,
    index,
    odd_lot,
    trading_halt,
    valuation_holdings,
)

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(
    registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None
) -> None:
    """Register the OTC group's MCP tools (D5)."""
    index.register_tools(registrar, client)
    odd_lot.register_tools(registrar, client)
    trading_halt.register_tools(registrar, client)
    daily_close.register_tools(registrar, client)
    exright.register_tools(registrar, client)
    valuation_holdings.register_tools(registrar, client)
    history.register_tools(registrar, client)
