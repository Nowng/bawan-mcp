"""Macro-economic tool group: 國發會景氣指標/PMI, 中央銀行匯率.

D8 lands the macro group: exchange_rates (CBC) + ndc_indicators (NDC).
"""

from typing import TYPE_CHECKING, Optional

from . import exchange_rates, ndc_indicators

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(
    registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None
) -> None:
    """Register the macro group's MCP tools (D8)."""
    exchange_rates.register_tools(registrar, client)
    ndc_indicators.register_tools(registrar, client)
