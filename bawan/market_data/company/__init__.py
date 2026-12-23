"""Company tool group.

D1 lands the listing tools; D2 extends this group with basic_info / ESG / financials / news.
"""

from typing import TYPE_CHECKING, Optional

from . import basic_info, esg, financials, listing, news

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(
    registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None
) -> None:
    """Register the company group's MCP tools (D1: listing; D2 adds the rest)."""
    listing.register_tools(registrar, client)
    basic_info.register_tools(registrar, client)
    esg.register_tools(registrar, client)
    financials.register_tools(registrar, client)
    news.register_tools(registrar, client)
