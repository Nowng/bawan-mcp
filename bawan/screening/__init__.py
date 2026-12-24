# P3c wiring: bawan convention per p3c-impl-map.md R8 (mirrors bawan/backtest/__init__.py).
"""Registry discovery entry point for the screening domain (lazy wiring).

Nothing is imported at package level: ``register_tools`` resolves the engine,
the market-data seam and both tool modules inside the function, so importing
``bawan.screening`` never touches the database or the network. Configure
before register (impl-map R8): the momentum service is built as
``ScreeningService(engine, market_data=PriceHistoryAdapter(...))`` -- the same
seam P3a/P3b use -- and the value tools register themselves over the TWSE
client directly.
"""

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar


def register_tools(registrar: "ToolRegistrar", client: Optional["TWSEAPIClient"] = None) -> None:
    """Registry discovery entry — configure before register (impl-map R8)."""
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.config import get_platform_settings
    from bawan.platform.db import create_engine_from_settings
    from bawan.screening import custom_service, tools, value_tools
    from bawan.screening.service import ScreeningService
    from bawan.technical.price_adapter import PriceHistoryAdapter

    settings = get_platform_settings()
    engine = create_engine_from_settings(settings.database)
    twse_client = client or TWSEAPIClient.get_instance()
    price_adapter = PriceHistoryAdapter(twse_client)
    tools.configure(
        ScreeningService(
            engine,
            market_data=price_adapter,
        )
    )
    # P2 roadmap Task 6: custom open-criteria screening (three-source wiring).
    custom_service.configure(
        custom_service.CustomScreenService(
            twse_client,
            market_data=price_adapter,
            engine=engine,
        )
    )
    tools.register(registrar)
    value_tools.register_tools(registrar, client)
