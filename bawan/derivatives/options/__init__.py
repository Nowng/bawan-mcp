"""bawan.derivatives.options — 選擇權 IV／Greeks／曲面域（§3c）。

逆向來源：Black-76（1976）期貨選擇權定價模型，純 numpy 重寫（不引 scipy，
defer `[portfolio-opt]` extra 的 scipy 約束；roadmap §3c／§6 裁決）。IV 以牛頓法
反解、二分保底。本域為**純計算**（無 I/O、無外部資料源）：工具吃呼叫端供給的
報價列與標的期貨價；資料餵入沿用既有 TAIFEX／FinMind 工具，live-fetch wrapper
列為 follow-up。

工具：options_implied_volatility、options_greeks、options_iv_surface（皆唯讀）。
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
    """Registry discovery entry point（bawan 慣例；純計算域無 extra 依賴，恆註冊）。

    `client` 保留以符合域簽名，本域不使用（無 I/O）。
    """
    from bawan.derivatives.options import tools
    from bawan.derivatives.options.service import OptionsService

    tools.configure(OptionsService())
    tools.register(registrar)
