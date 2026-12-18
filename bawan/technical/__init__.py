"""Technical (技術分析) tool domain (P2d): adjusted price history plus derived indicators.

Three tool modules land through :func:`register_tools`: ``price_tools`` (還原權息日K and
list-based indicator tools, ported from TWSEMCPServer), ``ta_tools`` (pandas-frame
RSI/MACD/support-resistance/full-analysis tools over :class:`TechnicalService`, ported
from maverick-mcp, renamed per R2), and ``talib_tools`` (Phase 1a TA-Lib 指標引擎:
catalog + curated compute tools, optional ``indicators`` extra). The service's
price-history seam is ``PriceHistoryAdapter`` (contract §3 glue); P3a may swap in the
real ``MarketDataService`` behind the same ``PriceHistorySource`` Protocol.
"""

import logging
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient
    from ..platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the technical tool group's MCP tools."""
    from ..platform.api_client import TWSEAPIClient
    from . import price_tools, ta_tools, talib_tools
    from .price_adapter import PriceHistoryAdapter
    from .service import TechnicalService

    if client is None:
        client = TWSEAPIClient.get_instance()  # api_client.py:120
    ta_tools.configure(TechnicalService(PriceHistoryAdapter(client)))
    price_tools.register_tools(registrar, client)
    ta_tools.register(registrar)

    # Phase 1a: TA-Lib indicator engine (optional `indicators` extra). Absence contract
    # mirrors backtest/research: one warning, zero talib tools — the existing tools above
    # keep working either way.
    if talib_tools.talib_available():
        talib_tools.configure(PriceHistoryAdapter(client))
        talib_tools.register(registrar)
    else:
        logger.warning(
            "TA-Lib not installed: technical indicator engine tools "
            "(technical_indicator_info, technical_compute_indicator) not registered; "
            "install the 'indicators' extra: pip install 'bawan-mcp[indicators]'"
        )
