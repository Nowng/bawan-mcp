"""TAIFEX (期貨交易所) tool group: 10 tool modules ported from TWSEMCPServer ``tools/taifex/``.

Modules: daily_market_report, futures_position, institutional_details, institutional_general,
intraday, large_traders_oi, margin, options_analytics, put_call_ratio, trading_statistics.
The reference ``tools/taifex/__init__.py`` is docstring-only (dynamic discovery); bawan wires
the group explicitly here, same pattern as every other domain package.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the taifex tool group's MCP tools."""
    from . import (
        daily_market_report,
        futures_position,
        institutional_details,
        institutional_general,
        intraday,
        large_traders_oi,
        margin,
        options_analytics,
        put_call_ratio,
        trading_statistics,
    )

    daily_market_report.register_tools(registrar, client)
    futures_position.register_tools(registrar, client)
    institutional_details.register_tools(registrar, client)
    institutional_general.register_tools(registrar, client)
    intraday.register_tools(registrar, client)
    large_traders_oi.register_tools(registrar, client)
    margin.register_tools(registrar, client)
    options_analytics.register_tools(registrar, client)
    put_call_ratio.register_tools(registrar, client)
    trading_statistics.register_tools(registrar, client)
