"""History tool group.

D3/D3b land the history tools: the simple history set (stock day OHLCV, monthly average
close, TAIEX index history, market turnover, valuation ratios), per-stock monthly/yearly
aggregates, the whole-market daily close snapshot, and ex-right results / index-board
history.

Phase 1b adds the cached price-history tools (``market_data_get_price_history`` and
``market_data_get_price_history_batch``) from :mod:`.price_history`. The rtk A1 port
adds ``market_data_list_symbols`` from :mod:`.symbols` (same lazy Phase 1b seam).
"""

from typing import TYPE_CHECKING, Optional

from . import daily_close, exright_indices, monthly_yearly, simple

if TYPE_CHECKING:
    from ...platform.api_client import TWSEAPIClient
    from ...platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Register the history group's MCP tools (D3: simple + monthly_yearly; D3b: daily_close + exright_indices).

    Phase 1b: lazy wiring (screening/impl-map R8 pattern) — nothing that touches
    the database or the network is imported at package level; the engine, provider
    and service are resolved inside the function so importing this package is safe.
    """
    simple.register_tools(registrar, client)
    monthly_yearly.register_tools(registrar, client)
    daily_close.register_tools(registrar, client)
    exright_indices.register_tools(registrar, client)

    from ...platform.api_client import TWSEAPIClient
    from ...platform.config import get_platform_settings
    from ...platform.db import create_engine_from_settings
    from ...technical.price_adapter import PriceHistoryAdapter
    from ..services.price_history import PriceHistoryService
    from . import price_history, symbols

    api_client = client or TWSEAPIClient.get_instance()
    settings = get_platform_settings()
    engine = create_engine_from_settings(settings.database)
    price_history.configure(
        PriceHistoryService(
            engine,
            PriceHistoryAdapter(api_client),
            client=api_client,
        )
    )
    price_history.register_tools(registrar)

    # rtk A1: symbols enumeration tool (md_stocks ⋈ md_price_bars aggregate).
    symbols.configure(engine)
    symbols.register_tools(registrar)
