"""History tool group.

D3/D3b land the history tools: the simple history set (stock day OHLCV, monthly average
close, TAIEX index history, market turnover, valuation ratios), per-stock monthly/yearly
aggregates, the whole-market daily close snapshot, and ex-right results / index-board
history.
"""

from typing import TYPE_CHECKING, Optional

from . import daily_close, exright_indices, monthly_yearly, simple

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(
    registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None
) -> None:
    """Register the history group's MCP tools (D3: simple + monthly_yearly; D3b: daily_close + exright_indices)."""
    simple.register_tools(registrar, client)
    monthly_yearly.register_tools(registrar, client)
    daily_close.register_tools(registrar, client)
    exright_indices.register_tools(registrar, client)