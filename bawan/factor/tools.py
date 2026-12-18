"""§3A factor MCP 工具：factor_ic / factor_quantile_returns / factor_turnover。

接線慣例比照 bawan/portfolio/tools.py：module-level `_service` seam＋
`configure(service)`＋`_require_service()`；工具回 dict、例外轉
`{"status": "error", "error": str(exc)}`。三支皆唯讀。
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from bawan.factor.service import FactorService

if TYPE_CHECKING:
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

_READ_ONLY_ANNOTATIONS = {
    "read_only_hint": True,
    "destructive_hint": False,
    "idempotent_hint": True,
}

_service: FactorService | None = None


def configure(service: FactorService) -> None:
    """Wire the module-level service instance every tool function calls through.

    The server assembly phase will replace this globals-based wiring with
    proper dependency injection; this module-level seam keeps the tool
    functions themselves free of any service-construction concerns.
    """
    global _service
    _service = service


def _require_service() -> FactorService:
    if _service is None:
        raise RuntimeError("factor.tools: configure(service) was not called")
    return _service


async def factor_ic(records: list[dict], horizon: int = 5) -> dict[str, Any]:
    """計算因子 IC（Information Coefficient）統計：逐日截面 Spearman 相關。

    records: 因子記錄列表，每筆 {"ticker": "2330", "date": "2024-01-02", "value": 1.5}。
    horizon: 前視報酬天數（預設 5）。回傳 ic 序列、ic_mean、ic_std、icir、t_stat、coverage。
    """
    try:
        service = _require_service()
        return await service.analyze_ic(records, horizon=horizon)
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def factor_quantile_returns(
    records: list[dict], horizon: int = 5, n_quantiles: int = 5
) -> dict[str, Any]:
    """因子分數量化前視報酬：逐日 rank-based 分桶，spread = 最高桶 − 最低桶。

    records 格式同 factor_ic；n_quantiles: 分數量數（預設 5，最低為 quantile 1）。
    """
    try:
        service = _require_service()
        return await service.analyze_quantile_returns(
            records, horizon=horizon, n_quantiles=n_quantiles
        )
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def factor_turnover(records: list[dict], periods: int = 1) -> dict[str, Any]:
    """因子 turnover：rank 自相關（periods 期），turnover = 1 − autocorrelation。

    純因子統計、不取價格資料。records 格式同 factor_ic。
    """
    try:
        service = _require_service()
        return await service.analyze_turnover(records, periods=periods)
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


_READ_ONLY_TOOLS = [factor_ic, factor_quantile_returns, factor_turnover]


def register(registrar: ToolRegistrar) -> None:
    """Register the three read-only factor tools on `mcp`."""
    for fn in _READ_ONLY_TOOLS:
        registrar.tool(name=fn.__name__, annotations=_READ_ONLY_ANNOTATIONS)(fn)
