"""bawan.derivatives.options — 選擇權 IV／Greeks／曲面域（§3c）。

逆向來源：Black-76（1976）期貨選擇權定價模型，純 numpy 重寫（不引 scipy，
defer `[portfolio-opt]` extra 的 scipy 約束；roadmap §3c／§6 裁決）。IV 以牛頓法
反解、二分保底。核心三支工具為**純計算**（無 I/O、無外部資料源）：吃呼叫端供給的
報價列與標的期貨價。`options_iv_surface_live` 為 live-fetch wrapper（§3C follow-up）：
自動抓 FinMind TXO 結算價＋TAIFEX 標的期貨價（缺席降級 parity），再委派同一計算核心
（見 `live_source.py`；dataprobe 已驗證 FinMind 免費層可用）。

工具：options_implied_volatility、options_greeks、options_iv_surface、
options_iv_surface_live（皆唯讀）。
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
    """Registry discovery entry point（bawan 慣例；純計算核心無 extra 依賴，恆註冊）。

    `client`（TAIFEX）传给 live-fetch wrapper `options_iv_surface_live` 读標的期貨結算價；
    純計算三支工具不使用它。client 為 None 時 live wrapper 降級 put-call parity。
    """
    from bawan.derivatives.options import tools
    from bawan.derivatives.options.service import OptionsService

    tools.configure(OptionsService(), client=client)
    tools.register(registrar)
