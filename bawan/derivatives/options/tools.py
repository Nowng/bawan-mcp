"""§3c Options MCP 工具：options_implied_volatility / options_greeks / options_iv_surface
／options_iv_surface_live。

接線慣例比照 bawan/factor/tools.py：module-level `_service` seam＋`configure(service)`＋
`_require_service()`；工具回 dict、例外轉 `{"status": "error", "error": str(exc)}`。
前三支唯讀、**純計算**（無 I/O）——吃呼叫端供給的報價列與標的期貨價，做 Black-76
反解／Greeks／曲面彙總。`options_iv_surface_live` 為 **live-fetch wrapper**（§3C
follow-up）：自動抓 FinMind TXO 結算價＋TAIFEX 標的期貨價（缺席降級 parity），再委派
同一 `OptionsService` 計算（見 `live_source.py`）。

無風利率 r 默认 1.75%（`DEFAULT_RATE`，dataprobe 未決事項 #1 建議值），可由 `rate`
參數覆蓋；時間計價採日曆日／365；`expiry`／`as_of`／`trade_date` 為 ISO 字串（YYYY-MM-DD）。
"""

from __future__ import annotations

import logging
from datetime import date
from typing import TYPE_CHECKING, Any

from bawan.derivatives.options.service import DEFAULT_RATE, OptionsService

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

_READ_ONLY_ANNOTATIONS = {
    "read_only_hint": True,
    "destructive_hint": False,
    "idempotent_hint": True,
}

_service: OptionsService | None = None
_client: TWSEAPIClient | None = None


def configure(service: OptionsService, client: TWSEAPIClient | None = None) -> None:
    """Wire the module-level service (and optional TAIFEX client) the tools call through.

    The server assembly phase will replace this globals-based wiring with proper
    dependency injection; this module-level seam keeps the tool functions free of
    any service-construction concerns. ``client`` is only used by the live-fetch
    wrapper (``options_iv_surface_live``) to read TAIFEX futures settlement; when
    absent that tool degrades to put-call parity for the underlying price.
    """
    global _service, _client
    _service = service
    _client = client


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


async def options_iv_surface_live(
    trade_date: str,
    contract_month: str | None = None,
    rate: float = DEFAULT_RATE,
    futures_price: float | None = None,
) -> dict[str, Any]:
    """Live TXO IV 曲面：自動抓 FinMind 選擇權結算價＋TAIFEX 標的期貨價計算曲面。

    trade_date: 估價基準日 ISO 字串（YYYY-MM-DD）。contract_month: 契約 token——月選
    ``YYYYMM``（如 202701）、週選 ``YYYYMMW#``（第 # 個週三）／``YYYYMMF#``（第 # 個週五），
    或 ``YYYYMMW``／``YYYYMMF``（該月全部週選）；預設取到期日嚴格的晚於 trade_date 的最近
    月選（第三個週三到期）。rate:
    年化無風利率（預設 1.75%）。futures_price: 显式標的期貨價（覆盖 TAIFEX／parity 自動
    解析）。標的價 F 解析順序：显式 futures_price → TAIFEX 結算價 → put-call parity
    中位數。需 FINMIND_API_TOKEN 環境變數；FinMind 無列或 F 不可解時回 {"status": "error"}。
    回傳 iv_surface 結果（contracts／solved／skipped／summary）再加 provenance（資料源、
    contract、到期日、F 及其來源）。
    """
    try:
        service = _require_service()
        from bawan.derivatives.options.live_source import build_live_surface

        return await build_live_surface(
            service,
            _client,
            date.fromisoformat(trade_date),
            contract_month=contract_month,
            rate=rate,
            futures_price=futures_price,
        )
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


def options_compute_payoffs(
    legs: list[dict[str, Any]],
    underlying_price: float,
    price_grid: list[float] | None = None,
) -> dict[str, Any]:
    """期權組合到期損益曲線（Black-76 域純 numpy 延伸：只算到期內在價值、無 I/O）。

    legs: 非空 list[dict]，每腿 {type: 'call'|'put'|'stock', side: 'long'|'short',
    strike: float（stock 腿免）, expiry: 'YYYY-MM-DD'（stock 腿免）, premium?: float,
    quantity?: int=1}。v1 約束：所有非 stock 腿必須同一 expiry；premium 省略＝0
    （純內在價值，回傳標 premium_source='intrinsic'），不做理論權利金推算（裁示 1）。
    stock 腿 premium 欄位＝持股成本。underlying_price: 標的價——語意為 TXO 期貨價
    （裁示 6），現金交割。price_grid: 自選評估價列；省略時 strikes ±10% 展開 201 點。
    回傳 {points:[{price,pnl}...], breakevens, max_profit, max_loss, legs_normalized,
    premium_source, underlying_price}；max_profit/max_loss 為 grid 掃描極值。
    """
    try:
        from bawan.derivatives.options.payoff import compute_payoffs

        return compute_payoffs(legs, underlying_price, price_grid)
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


_READ_ONLY_TOOLS = [
    options_compute_payoffs,
    options_implied_volatility,
    options_greeks,
    options_iv_surface,
    options_iv_surface_live,
]


def register(registrar: ToolRegistrar) -> None:
    """Register the read-only options tools on `mcp`."""
    for fn in _READ_ONLY_TOOLS:
        registrar.tool(name=fn.__name__, annotations=_READ_ONLY_ANNOTATIONS)(fn)
