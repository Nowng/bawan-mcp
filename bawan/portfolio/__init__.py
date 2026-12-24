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
    from collections.abc import Awaitable, Callable

    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar
    from bawan.portfolio.market_adapter import PortfolioMarketData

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


def _quote_fetcher(market_data: "PortfolioMarketData") -> "Callable[[str], Awaitable[dict | None]]":
    """Build the alerts quote seam: ``get_quote`` → dict, failures/停牌 → None."""

    async def fetch(symbol: str) -> dict | None:
        try:
            quote = await market_data.get_quote(symbol)
        except Exception:  # noqa: BLE001 — no quote available == 停牌 for alerts
            return None
        if quote is None or quote.price is None:
            return None
        return {
            "price": float(quote.price),
            "change_percent": float(quote.change_percent),
            "volume": int(quote.volume),
        }

    return fetch


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """P3b discovery entry — mirrors maverick assembly.py:53-77."""
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.config import get_platform_settings
    from bawan.platform.db import create_engine_from_settings
    from bawan.platform.scheduler import get_scheduler_service
    from bawan.portfolio.alerts import price_alert_scan_sync
    from bawan.portfolio.market_adapter import PortfolioMarketData
    from bawan.portfolio.service import PortfolioService
    from bawan.portfolio.service_journal import JournalService
    from bawan.technical.price_adapter import PriceHistoryAdapter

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
    # P2 roadmap Task 3/4 — price-alert rule tools + scan seam (pull-based;
    # 排程通道經共享 SchedulerService 單例，同名注册重入是安全的 no-op)。
    portfolio_tools_alerts.configure(
        engine,
        quote_fetcher=_quote_fetcher(market_data),
        price_adapter=PriceHistoryAdapter(client),
    )
    try:
        get_scheduler_service().register_task("price_alert_scan", price_alert_scan_sync)
    except ValueError:
        pass  # already registered (register_tools called more than once)
    portfolio_tools.register(registrar)
