"""§3D scheduler tools 測試：payload contract＋availability contract。

Plan §3D 測試清單 4-5：add/list/remove/run_now payload、error payload、
last_error 記錄、availability（monkeypatch is_available→False 零註冊＋
warning；True 四工具在）。Availability 测试模式照
tests/portfolio/test_tools_availability.py（portfolio-opt 前例）。
"""

import logging

import pytest
from fastmcp import FastMCP

from bawan.platform.registry import ToolRegistrar
from bawan.platform.scheduler import SchedulerService
from bawan.scheduler import tools


@pytest.fixture(autouse=True)
def _service():
    svc = SchedulerService()
    tools.configure(svc)
    yield svc
    tools.configure(None)
    svc.shutdown()


# ---------------------------------------------------------------- payloads


async def test_add_job_success(_service):
    out = await tools.scheduler_add_job("j1", "noop", "0 2 * * *")
    assert out["status"] == "success"
    job = out["job"]
    assert job["name"] == "j1"
    assert job["task"] == "noop"
    assert job["cron"] == "0 2 * * *"
    assert job["status"] == "scheduled"
    assert job["run_count"] == 0


async def test_add_job_error_payloads(_service):
    await tools.scheduler_add_job("j1", "noop", "* * * * *")
    dup = await tools.scheduler_add_job("j1", "noop", "* * * * *")
    assert dup["status"] == "error"
    assert "already exists" in dup["error"]

    ghost = await tools.scheduler_add_job("j2", "ghost", "* * * * *")
    assert ghost["status"] == "error"
    assert "unknown task" in ghost["error"]

    bad_cron = await tools.scheduler_add_job("j3", "noop", "nope")
    assert bad_cron["status"] == "error"


async def test_list_jobs_payload(_service):
    empty = await tools.scheduler_list_jobs()
    assert empty == {"status": "success", "jobs": [], "count": 0}

    await tools.scheduler_add_job("j1", "noop", "* * * * *")
    out = await tools.scheduler_list_jobs()
    assert out["status"] == "success"
    assert out["count"] == 1
    assert out["jobs"][0]["name"] == "j1"


async def test_remove_job_payloads(_service):
    await tools.scheduler_add_job("j1", "noop", "* * * * *")
    out = await tools.scheduler_remove_job("j1")
    assert out["status"] == "success"
    assert out["removed"] == "j1"
    assert out["task"] == "noop"

    miss = await tools.scheduler_remove_job("j1")
    assert miss["status"] == "error"
    assert "no such job" in miss["error"]


async def test_run_now_payload(_service):
    await tools.scheduler_add_job("j1", "noop", "* * * * *")
    out = await tools.scheduler_run_now("j1")
    assert out == {"status": "success", "job": "j1", "result": "noop"}

    miss = await tools.scheduler_run_now("ghost")
    assert miss["status"] == "error"
    assert "no such job" in miss["error"]


async def test_run_now_task_error_payload_and_last_error(_service):
    def boom():
        raise RuntimeError("boom")

    _service.register_task("boom", boom)
    await tools.scheduler_add_job("b", "boom", "* * * * *")

    out = await tools.scheduler_run_now("b")
    assert out["status"] == "error"
    assert out["job"] == "b"
    assert "boom" in out["error"]

    listed = await tools.scheduler_list_jobs()
    rec = listed["jobs"][0]
    assert rec["status"] == "error"
    assert rec["last_error"] == "boom"
    assert rec["run_count"] == 1


# ------------------------------------------------------------- availability


async def test_register_skips_tools_when_extra_unavailable(monkeypatch, caplog):
    monkeypatch.setattr(tools, "is_available", lambda: False)
    mcp = FastMCP("test")

    with caplog.at_level(logging.WARNING):
        tools.register(ToolRegistrar(mcp))

    names = {t.name for t in await mcp.list_tools()}
    assert not any(n.startswith("scheduler_") for n in names)
    assert any("scheduler" in record.message.lower() for record in caplog.records)


async def test_register_attaches_tools_when_extra_available(monkeypatch):
    monkeypatch.setattr(tools, "is_available", lambda: True)
    mcp = FastMCP("test")

    tools.register(ToolRegistrar(mcp))

    names = {t.name for t in await mcp.list_tools()}
    assert {
        "scheduler_add_job",
        "scheduler_list_jobs",
        "scheduler_remove_job",
        "scheduler_run_now",
    } <= names


async def test_not_configured_raises_error_payload():
    tools.configure(None)
    out = await tools.scheduler_list_jobs()
    assert out["status"] == "error"
    assert "not configured" in out["error"]
