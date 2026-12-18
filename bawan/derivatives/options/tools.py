"""§3c Options MCP 工具：options_implied_volatility / options_greeks / options_iv_surface。

接線慣例比照 bawan/factor/tools.py：module-level `_service` seam＋`configure(service)`＋
`_require_service()`；工具回 dict、例外轉 `{"status": "error", "error": str(exc)}`。
三支皆唯讀、**純計算**（無 I/O）——吃呼叫端供給的報價列與標的期貨價，做 Black-76
反解／Greeks／曲面彙總。資料餵入沿用既有 TAIFEX／FinMind 工具；live-fetch wrapper
列為 follow-up（dataprobe 已驗證 FinMind 免費層可用）。

無風利率 r 默认 1.75%（`DEFAULT_RATE`，dataprobe 未決事項 #1 建議值），可由 `rate`
參數覆蓋；時間計價採日曆日／365；`expiry`／`as_of` 為 ISO 字串（YYYY-MM-DD）。
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from bawan.derivatives.options.service import DEFAULT_RATE, OptionsService

if TYPE_CHECKING:
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

_READ_ONLY_ANNOTATIONS = {
    "read_only_hint": True,
    "destructive_hint": False,
    "idempotent_hint": True,
}

_service: OptionsService | None = None


def configure(service: OptionsService) -> None:
    """Wire the module-level service instance every tool function calls through.

    The server assembly phase will replace this globals-based wiring with proper
    dependency injection; this module-level seam keeps the tool functions free of
    any service-construction concerns.
    """
    global _service
    _service = service


def _require_service() -> OptionsService:
    if _service is None:
        raise RuntimeError("options.tools: configure(service) was not called")
    return _service


def options_implied_volatility(
    market_price: float,
    futures_price: float,
    strike: float,
    expiry: str,
    rate: float = DEFAULT_RATE,
    option_type: str = "call",
    as_of: str | None = None,
) -> dict[str, Any]:
    """由市場價反解 Black-76 隐含波動率（IV；牛頓法＋二分保底，純 numpy 不引 scipy）。

    market_price: 選擇權市場價（結算價或close，正數）。futures_price: 標的期貨價（正數）。
    strike: 履約價（正數）。expiry: 到期日 ISO 字串（YYYY-MM-DD）。rate: 年化無風利率
    （預設 0.0175＝1.75%）。option_type: 'call' 或 'put'。as_of: 估價基準日 ISO 字串
    （預設今日）。回傳 implied_volatility（小數，0.22＝22%）、price_at_iv（核對用理論價）
    與輸入快照。IV 無解（市場價超出可解區間）或欄位非法時回 {"status": "error"}。
    """
    try:
        service = _require_service()
        return service.implied_volatility(
            market_price=market_price,
            futures_price=futures_price,
            strike=strike,
            expiry=expiry,
            rate=rate,
            option_type=option_type,
            as_of=as_of,
        )
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


def options_greeks(
    futures_price: float,
    strike: float,
    expiry: str,
    volatility: float,
    rate: float = DEFAULT_RATE,
    option_type: str = "call",
    as_of: str | None = None,
) -> dict[str, Any]:
    """Black-76 解析式 Greek：delta／gamma／vega／theta（＋理論價）。

    futures_price／strike 同前。expiry: 到期日 ISO 字串。volatility: 年化波動率（小數，
    0.22＝22%）。rate: 年化無風利率（預設 1.75%）。option_type／as_of 同前。慣例：
    delta＝∂price/∂F、gamma＝∂²price/∂F²、vega 每 1.00 波動（除以 100 得每 vol point）、
    theta 年化。回傳 {status, delta, gamma, vega, theta, price, ...輸入快照}。
    """
    try:
        service = _require_service()
        return service.greeks(
            futures_price=futures_price,
            strike=strike,
            expiry=expiry,
            volatility=volatility,
            rate=rate,
            option_type=option_type,
            as_of=as_of,
        )
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


def options_iv_surface(
    rows: list[dict],
    futures_price: float,
    rate: float = DEFAULT_RATE,
    as_of: str | None = None,
) -> dict[str, Any]:
    """单日全履约价 IV 曲面：逐列反解 IV ＋ 曲面彙總（ATM／OI 加權／均值）。

    rows: list[dict]，每筆需 strike／option_type／expiry／市場價（settlement_price 優先、
    close 其次、market_price 備援）；可帶 open_interest／volume／option_id 當標籤。futures_price: 標的期貨價。
    rate／as_of 同前。無法反解或欄位缺漏的列跳過並記於 skipped；全數無法反解則回 error。
    回傳 contracts（逐列 IV）、solved／skipped 計數、summary（atm_call_iv／atm_put_iv／
    mean_iv／oi_weighted_iv／min·max_strike）。
    """
    try:
        service = _require_service()
        return service.iv_surface(
            rows=rows,
            futures_price=futures_price,
            rate=rate,
            as_of=as_of,
        )
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


_READ_ONLY_TOOLS = [options_implied_volatility, options_greeks, options_iv_surface]


def register(registrar: ToolRegistrar) -> None:
    """Register the three read-only options tools on `mcp`."""
    for fn in _READ_ONLY_TOOLS:
        registrar.tool(name=fn.__name__, annotations=_READ_ONLY_ANNOTATIONS)(fn)
