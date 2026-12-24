"""Public API of the portfolio domain.

The recommended import surface for this domain's payload types and entry
points. Import from `bawan.portfolio`, not from the individual
submodules.
"""

from typing import TYPE_CHECKING, Optional

from bawan.portfolio.config import get_portfolio_settings
from bawan.portfolio.ledger import (
    add_shares,
    portfolio_metrics,
    position_value,
    remove_shares,
)
from bawan.portfolio.service import PortfolioService
from bawan.portfolio.tools import configure, register
from bawan.portfolio.types import (
    ComparisonResult,
    CorrelationResult,
    PortfolioMetrics,
    PortfolioSnapshot,
    PositionPayload,
    PositionWithPrice,
    RemoveResult,
    RiskAnalysis,
)

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar

__all__ = [
    "PortfolioService",
    "PositionPayload",
    "PositionWithPrice",
    "PortfolioMetrics",
    "PortfolioSnapshot",
    "RemoveResult",
    "ComparisonResult",
    "CorrelationResult",
    "RiskAnalysis",
    "get_portfolio_settings",
    "configure",
    "register",
    "add_shares",
    "remove_shares",
    "position_value",
    "portfolio_metrics",
]


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """P3b discovery entry — mirrors maverick assembly.py:53-77."""
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.config import get_platform_settings
    from bawan.platform.db import create_engine_from_settings
    from bawan.portfolio.market_adapter import PortfolioMarketData
    from bawan.portfolio.service import PortfolioService
    from bawan.portfolio.service_journal import JournalService

    from . import tools as portfolio_tools
    from . import tools_alerts as portfolio_tools_alerts
    from . import tools_risk as portfolio_tools_risk

    if client is None:
        client = TWSEAPIClient.get_instance()
    settings = get_platform_settings()
    engine = create_engine_from_settings(settings.database)
    market_data = PortfolioMarketData(client)
    portfolio = PortfolioService(engine, market_data)
    journal = JournalService(engine)
    portfolio_tools.configure(portfolio, journal_service=journal)
    portfolio_tools_risk.configure(portfolio)
    # P2 roadmap Task 3 — price-alert rule tools use the same engine.
    portfolio_tools_alerts.configure(engine)
    portfolio_tools.register(registrar)
