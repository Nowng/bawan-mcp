"""§3d post_market_briefing MCP 工具壳（盘后日报编排）。

接线惯例比照 bawan/derivatives/options/tools.py：module-level `_service` seam＋
`configure(service)`＋`_require_service()`；工具回 dict、例外转
`{"status": "error", "error": str(exc)}`。本工具为 **async live-fetch wrapper**：
service 内部以 asyncio gather 平行抓六节（每节 to_thread＋超时上限，best-effort），
单节失败/超时不拖垮整体（顶层契约恒 success）。
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from bawan.briefing.service import BriefingService

if TYPE_CHECKING:
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

_READ_ONLY_ANNOTATIONS = {
    "read_only_hint": True,
    "destructive_hint": False,
    "idempotent_hint": True,
}

_service: BriefingService | None = None


def configure(service: BriefingService) -> None:
    """Wire the module-level service the tool calls through.

    Server assembly 阶段会换成正式 dependency injection；module-level seam 让工具
    函数本身不碰 service 建构细节（options/factor 同款惯例）。
    """
    global _service
    _service = service


def _require_service() -> BriefingService:
    if _service is None:
        raise RuntimeError("briefing.tools: configure(service) was not called")
    return _service


async def post_market_briefing(
    date: str | None = None,
    focus: list[str] | None = None,
) -> dict[str, Any]:
    """盘后日报：一次组装六节 market briefing（指数收盘／三大法人／券资转／大宗／重大讯息／注意股）。

    date: 报告日，YYYYMMDD 或 YYYY-MM-DD；省略时取最近交易日（只查一次、未发布不回退）。
    focus: 只跑选中的节（可选值：market_overview, institutional, credit, block_trades,
    news, movers）；省略时六节全跑。回传顶层恒
    ``{"status": "success", "date": "YYYYMMDD", "sections": {...}}``；每节
    ``{"status": "success", "data": ..., "note": None}``、单节失败/超时
    ``{"status": "error", "error": ...}``（不拖垮整体）、未发布
    ``{"status": "success", "data": None, "note": "not_yet_published"}``。
    institutional 节含全市场加总与个股前三强（按买卖超净额降冪）。
    """
    try:
        service = _require_service()
        return await service.build_briefing(date=date, focus=focus)
    except Exception as exc:  # noqa: BLE001 — 工具契约：例外一律转 error dict
        logger.exception("post_market_briefing failed")
        return {"status": "error", "error": str(exc)}


_READ_ONLY_TOOLS = [
    post_market_briefing,
]


def register(registrar: ToolRegistrar) -> None:
    """Register the read-only briefing tools on `mcp`."""
    for fn in _READ_ONLY_TOOLS:
        registrar.tool(name=fn.__name__, annotations=_READ_ONLY_ANNOTATIONS)(fn)
