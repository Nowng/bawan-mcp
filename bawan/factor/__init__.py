"""bawan.factor — 因子分析域（§3A）。

逆向來源：stock/alphalens-reloaded/（performance.py、utils.py）之 IC、
quantile returns、factor decay、rank autocorrelation 骨架；以 pandas/numpy
重寫、零 alphalens 執行期依賴。

工具：factor_ic、factor_quantile_returns、factor_turnover（皆唯讀）。
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

__all__ = ["register_tools"]


def register_tools(registrar: ToolRegistrar, client: TWSEAPIClient | None = None) -> None:
    """Registry discovery entry point (bawan convention; backtest precedent:
    guard, configure, register). 因子域無 extra 依賴，恆註冊。"""
    from bawan.factor import tools
    from bawan.factor.service import FactorService
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.technical.price_adapter import PriceHistoryAdapter

    tools.configure(
        FactorService(
            market_data=PriceHistoryAdapter(client or TWSEAPIClient.get_instance()),
        )
    )
    tools.register(registrar)
