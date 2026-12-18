"""bawan.scheduler — 行程內排程工具域（§3D）。

核心在 bawan/platform/scheduler.py（infra：BackgroundScheduler 封裝、
job/task registry）；registry discovery 跳過 platform 包
（bawan/platform/registry.py:191），本包僅是 MCP 工具外殼。

工具：scheduler_add_job、scheduler_list_jobs、scheduler_remove_job、
scheduler_run_now（availability contract：apscheduler 缺席 →
零工具註冊＋一行 warning，portfolio-opt 前例）。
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
    """Registry discovery entry point (bawan convention; backtest/factor
    precedent: guard, configure, register). 排程域無 client 依賴；
    service 自含（in-memory registry）。"""
    from bawan.platform.scheduler import SchedulerService
    from bawan.scheduler import tools

    tools.configure(SchedulerService())
    tools.register(registrar)
