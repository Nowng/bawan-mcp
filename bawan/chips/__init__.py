"""Chips (籌碼面) tool group: 9 tool modules ported from TWSEMCPServer ``tools/``.

Modules: block_trades_detail, foreign_holdings_history, institutional, institutional_amounts,
margin_balance, short_sale_lending (ported from ``tools/history/``), insiders
(``tools/mops/``), otc_institutional_summary (``tools/otc/``), shareholding_distribution
(``tools/tdcc/``). The reference discovers its tool modules dynamically
(``tools/__init__.py``); bawan wires the group explicitly here, same pattern as every other
domain package.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient
    from ..platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the chips tool group's MCP tools."""
    from . import (
        block_trades_detail,
        foreign_holdings_history,
        insiders,
        institutional,
        institutional_amounts,
        margin_balance,
        otc_institutional_summary,
        shareholding_distribution,
        short_sale_lending,
    )

    block_trades_detail.register_tools(registrar, client)
    foreign_holdings_history.register_tools(registrar, client)
    institutional.register_tools(registrar, client)
    institutional_amounts.register_tools(registrar, client)
    margin_balance.register_tools(registrar, client)
    short_sale_lending.register_tools(registrar, client)
    insiders.register_tools(registrar, client)
    otc_institutional_summary.register_tools(registrar, client)
    shareholding_distribution.register_tools(registrar, client)
