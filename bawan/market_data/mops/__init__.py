"""MOPS tool group (公開資訊觀測站).

Ported from ``TWSEMCPServer/tools/mops/`` (P2a Task D6, nodes
``bawan.marketdata.mops-*``). The group delegates to the per-topic modules,
which register the mops-tagged tools onto the shared registrar.
"""

from typing import TYPE_CHECKING, Optional

from . import (
    dividend,
    financial_statements,
    health_check,
    investor_conference,
    major_news,
    monthly_revenue,
    treasury_guarantees,
)

if TYPE_CHECKING:  # pragma: no cover - typing only
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the MOPS tools with the MCP instance."""
    dividend.register_tools(registrar, client)
    financial_statements.register_tools(registrar, client)
    health_check.register_tools(registrar, client)
    investor_conference.register_tools(registrar, client)
    major_news.register_tools(registrar, client)
    monthly_revenue.register_tools(registrar, client)
    treasury_guarantees.register_tools(registrar, client)
