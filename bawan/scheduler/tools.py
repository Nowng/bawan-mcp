"""§3D scheduler MCP tools: scheduler_add_job / scheduler_list_jobs /
scheduler_remove_job / scheduler_run_now.

Wiring 慣例照 bawan/factor/tools.py：module-level `_service` seam＋
`configure(service)`＋`_require_service()`；工具回 dict、例外轉
`{"status": "error", "error": str(exc)}`。Availability contract 照
portfolio-opt 前例：apscheduler 缺席時零工具註冊＋一行 warning
（bawan/portfolio/tools.py:460 前例）。
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from bawan.platform.scheduler import SchedulerService, is_available

if TYPE_CHECKING:
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

_READ_ONLY_ANNOTATIONS = {
    "read_only_hint": True,
    "destructive_hint": False,
    "idempotent_hint": True,
}
_ADD_ANNOTATIONS = {
    "read_only_hint": False,
    "destructive_hint": False,
    "idempotent_hint": False,
}
_REMOVE_ANNOTATIONS = {
    "read_only_hint": False,
    "destructive_hint": True,
    "idempotent_hint": False,
}

_service: SchedulerService | None = None


def configure(service: SchedulerService | None) -> None:
    """Wire the module-level service instance every tool function calls through."""
    global _service
    _service = service


def _require_service() -> SchedulerService:
    if _service is None:
        raise RuntimeError("scheduler service not configured")
    return _service


async def scheduler_add_job(
    name: str, task: str, cron: str, args: dict[str, Any] | None = None
) -> dict[str, Any]:
    """新增 cron job（行程內 APScheduler BackgroundScheduler）。

    Args:
        name: job 唯一名稱（同名已存在回 error）
        task: 白名單 task 名稱（內建 "noop"；未註冊回 error）
        cron: 5 欄位 cron 表示式（分 時 日 月 週，如 "0 2 * * *"）
        args: 傳給 task 的 dict 參數（可選）

    Returns:
        {"status": "success", "job": {"name", "task", "cron", "args",
         "status", "last_run", "last_error", "run_count"}} 或
        {"status": "error", "error": ...}
    """
    try:
        job = _require_service().add_job(name, task, cron, args)
        return {"status": "success", "job": job}
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def scheduler_list_jobs() -> dict[str, Any]:
    """列出所有排程 job（含状态：scheduled/ok/error、last_run、last_error）。

    Returns:
        {"status": "success", "jobs": [...], "count": N} 或
        {"status": "error", "error": ...}
    """
    try:
        jobs = _require_service().list_jobs()
        return {"status": "success", "jobs": jobs, "count": len(jobs)}
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def scheduler_remove_job(name: str) -> dict[str, Any]:
    """移除排程 job；不存在回 error。

    Args:
        name: job 名稱

    Returns:
        {"status": "success", "removed": name, "task": ...} 或
        {"status": "error", "error": ...}
    """
    try:
        removed = _require_service().remove_job(name)
        return {"status": "success", **removed}
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}


async def scheduler_run_now(name: str) -> dict[str, Any]:
    """立即同步執行一次 job 的 task（不走排程時間表）。

    Args:
        name: job 名稱

    Returns:
        成功：{"status": "success", "job": name, "result": ...}
        task 例外或 job 不存在：{"status": "error", "error": ...}
    """
    try:
        outcome = _require_service().run_now(name)
    except Exception as exc:  # noqa: BLE001 — 工具契約：任何失敗都轉 {"status":"error"}
        return {"status": "error", "error": str(exc)}
    if outcome["status"] == "ok":
        return {"status": "success", "job": name, "result": outcome.get("result")}
    return {"status": "error", "job": name, "error": outcome.get("error", "task failed")}


def register(registrar: ToolRegistrar) -> None:
    """Register the scheduler tools on `mcp` with honest annotations.

    Availability contract (portfolio-opt precedent): when the `[scheduler]`
    extra (APScheduler) is missing, register zero tools and log one warning
    — never raise at registration time.
    """
    if is_available():
        registrar.tool(name=scheduler_add_job.__name__, annotations=_ADD_ANNOTATIONS)(
            scheduler_add_job
        )
        registrar.tool(name=scheduler_remove_job.__name__, annotations=_REMOVE_ANNOTATIONS)(
            scheduler_remove_job
        )
        registrar.tool(name=scheduler_run_now.__name__, annotations=_ADD_ANNOTATIONS)(
            scheduler_run_now
        )
        registrar.tool(name=scheduler_list_jobs.__name__, annotations=_READ_ONLY_ANNOTATIONS)(
            scheduler_list_jobs
        )
    else:
        logger.warning(
            "scheduler tools not registered: scheduler extra missing (pip install 'bawan-mcp[scheduler]')"
        )
