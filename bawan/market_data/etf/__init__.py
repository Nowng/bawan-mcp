"""ETF tool group.

D7 lands the ETF tools: daily NAV / premium, SITCA holdings detail, basic info
(SITCA + TWSE + TPEx) and monthly scale / flow statistics.
"""

from typing import TYPE_CHECKING, Optional

from . import daily_nav, holdings, info, monthly_stats

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(
    registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None
) -> None:
    """Register the ETF group's MCP tools (D7: daily_nav + holdings + info + monthly_stats)."""
    daily_nav.register_tools(registrar, client)
    holdings.register_tools(registrar, client)
    info.register_tools(registrar, client)
    monthly_stats.register_tools(registrar, client)
