"""§3D 行程內排程器核心（APScheduler BackgroundScheduler 封裝）。

Spec: bawan.taalgo.scheduler（confirmed）；roadmap 裁決 5＝行程內 APScheduler
（bawan/2026-12-18-bawan-ta-algo-roadmap-plan.md:24、:91）。設計裁決：

- 核心放 platform/（infra）：registry discovery 跳過 platform 包
  （bawan/platform/registry.py:191 _INFRArastructure_PACKAGES），MCP 工具外殼在
  bawan/scheduler/（domain 包）。
- 模組匯入零 apscheduler 依賴：apscheduler 於方法內 lazy import，
  is_available() 以 find_spec 探測（bawan/portfolio/optimizer.py:28 前例）。
- BackgroundScheduler 延遲啟動：首次 add_job 才 start，未用排程的 process
  零背景執行緒。
- job registry 以 in-memory 為準；JSON 快照／程序重启还原列為延伸項
  （spec note 記錄，roadmap 未要求）。
- 同名 add → ValueError（不靜默覆蓋）；非法 cron → ValueError（APScheduler
  CronTrigger.from_crontab 抛出）；task 执行期例外 → 写进 job.last_error、
  排程 continues（_execute 吸收例外，APScheduler 看不到例外）。
- 僅支援同步 callable；async task 於 register_task 拒绝
  （AsyncIOScheduler 列為延伸項）。
- 排程參數預設：misfire_grace_time=300（超過 5 分鐘的 missed fire 跳過）、
  coalesce=True（多次 missed 合并一次）、max_instances=1（同一 job 不重叠）。
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import inspect
import logging
from collections.abc import Callable
from importlib.util import find_spec
from typing import Any

logger = logging.getLogger(__name__)


def is_available() -> bool:
    """availability 探測：scheduler extra（APScheduler）可否 import。

    以 find_spec 探測、不真 import（bawan/portfolio/optimizer.py:28 前例）。
    """
    return find_spec("apscheduler") is not None


def noop_task() -> str:
    """探測／範例用白名單 task：無操作，回傳標記字串。"""
    return "noop"


@dataclasses.dataclass
class JobRecord:
    """一個排程 job 的完整狀態（in-memory registry 的 value）。"""

    name: str
    task: str
    cron: str
    args: dict[str, Any]
    func: Callable[..., Any]
    status: str = "scheduled"
    last_run: str | None = None
    last_error: str | None = None
    run_count: int = 0


class SchedulerService:
    """行程內 cron 排程：add/remove/list/run_now ＋ task registry。"""

    def __init__(self) -> None:
        self._jobs: dict[str, JobRecord] = {}
        self._tasks: dict[str, Callable[..., Any]] = {"noop": noop_task}
        self._scheduler: Any = None  # BackgroundScheduler；延遲啟動

    # ------------------------------------------------------------------ tasks

    def register_task(self, name: str, func: Callable[..., Any]) -> None:
        """注册可被排程的 task（同步 callable）。

        同名注册 → ValueError（不静默覆盖）；async callable → ValueError
        （AsyncIOScheduler 列為延伸項）。內建 "noop"；呼叫端（如 CLI
        one-shot 或 future domain 接线）以此扩充白名单。
        """
        if name in self._tasks:
            raise ValueError(f"task already registered: {name}")
        if not callable(func):
            raise TypeError(f"task must be callable: {name}")
        if inspect.iscoroutinefunction(func):
            raise ValueError(f"async tasks not supported (yet): {name}")
        self._tasks[name] = func

    def list_tasks(self) -> list[str]:
        """目前白名單上的 task 名稱（sorted）。"""
        return sorted(self._tasks)

    # ------------------------------------------------------------------- jobs

    def add_job(
        self, name: str, task: str, cron: str, args: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """新增 cron job。

        同名 → ValueError；未知 task → ValueError；非法 cron → ValueError
        （CronTrigger.from_crontab）。成功回傳 job dict（JSON-safe）。
        """
        if name in self._jobs:
            raise ValueError(f"job already exists: {name}")
        if task not in self._tasks:
            raise ValueError(f"unknown task: {task!r} (registered: {self.list_tasks()})")
        if args is None:
            args = {}
        if not isinstance(args, dict):
            raise TypeError("args must be a dict")
        from apscheduler.triggers.cron import CronTrigger

        trigger = CronTrigger.from_crontab(cron)  # 非法格式抛 ValueError
        rec = JobRecord(name=name, task=task, cron=cron, args=dict(args), func=self._tasks[task])
        self._ensure_scheduler()
        self._scheduler.add_job(
            self._execute,
            trigger,
            id=name,
            kwargs={"name": name},
            name=name,
            misfire_grace_time=300,
            coalesce=True,
            max_instances=1,
        )
        self._jobs[name] = rec
        logger.info("scheduler job added: %s task=%s cron=%r", name, task, cron)
        return self._job_dict(rec)

    def remove_job(self, name: str) -> dict[str, Any]:
        """移除 job；不存在 → ValueError。成功回傳 {"removed": name, "task": ...}。"""
        if name not in self._jobs:
            raise ValueError(f"no such job: {name}")
        rec = self._jobs.pop(name)
        self._ensure_scheduler()
        try:
            self._scheduler.remove_job(name)
        except Exception:  # APScheduler JobLookupError 等；registry 已移除，不阻断
            logger.warning("scheduler backend remove_job failed for %s", name, exc_info=True)
        logger.info("scheduler job removed: %s", name)
        return {"removed": name, "task": rec.task}

    def list_jobs(self) -> list[dict[str, Any]]:
        """所有 job 的 dict 列表（插入順）。"""
        return [self._job_dict(rec) for rec in self._jobs.values()]

    def run_now(self, name: str) -> dict[str, Any]:
        """同步執行一次 job 的 task（不走排程、立即執行）。

        job 不存在 → ValueError。回傳 {"status": "ok", "result": ...} 或
        {"status": "error", "error": ...}；成/败都更新 job 状态（last_run/
        last_error/run_count）。
        """
        if name not in self._jobs:
            raise ValueError(f"no such job: {name}")
        return self._execute(name)

    # ---------------------------------------------------------------- internals

    def _execute(self, name: str) -> dict[str, Any]:
        """执行 task 并记录状态；例外吸收进 last_error（排程 continues）。"""
        rec = self._jobs.get(name)
        if rec is None:
            return {"status": "error", "error": f"job vanished: {name}"}
        rec.run_count += 1
        try:
            value = rec.func(**rec.args)
        except Exception as exc:  # noqa: BLE001 — 排程器必须吸收 task 例外
            rec.status = "error"
            rec.last_error = str(exc)
            logger.warning("scheduler job %s failed: %s", name, exc)
            return {"status": "error", "job": name, "error": str(exc)}
        rec.status = "ok"
        rec.last_error = None
        rec.last_run = dt.datetime.now().isoformat(timespec="seconds")
        return {"status": "ok", "job": name, "result": value}

    def _ensure_scheduler(self) -> None:
        """首次需要时才建立并启动 BackgroundScheduler。"""
        if self._scheduler is None:
            from apscheduler.schedulers.background import BackgroundScheduler

            self._scheduler = BackgroundScheduler()
            self._scheduler.start()
            logger.info("BackgroundScheduler started")

    def shutdown(self) -> None:
        """停止背景 scheduler（test teardown／process 结束用）。"""
        if self._scheduler is not None:
            self._scheduler.shutdown(wait=False)
            self._scheduler = None
            logger.info("BackgroundScheduler stopped")

    @staticmethod
    def _job_dict(rec: JobRecord) -> dict[str, Any]:
        return {
            "name": rec.name,
            "task": rec.task,
            "cron": rec.cron,
            "args": dict(rec.args),
            "status": rec.status,
            "last_run": rec.last_run,
            "last_error": rec.last_error,
            "run_count": rec.run_count,
        }


# -- 行程內單例（P2 roadmap Task 4） ------------------------------------------

_scheduler_service: SchedulerService | None = None


def get_scheduler_service() -> SchedulerService:
    """回傳行程內共用的 SchedulerService 單例（lazy 建立）。

    MCP 工具層與 domain wiring 共享同一實例，避免每個 caller 各建一個
    BackgroundScheduler。測試可 monkeypatch ``_scheduler_service`` 重設。
    """
    global _scheduler_service
    if _scheduler_service is None:
        _scheduler_service = SchedulerService()
    return _scheduler_service
