"""§3D scheduler 核心測試（bawan/platform/scheduler.py）。

Plan §3D 測試清單：happy path（add→list→run_now→remove）、非法 cron／同名
add／remove 不存在 error、task 例外记錄 last_error 且排程 continues、
async task 拒绝、lazy start。
"""

import pytest

from bawan.platform.scheduler import SchedulerService


@pytest.fixture()
def svc():
    s = SchedulerService()
    yield s
    s.shutdown()


# ---------------------------------------------------------------- happy path


def test_add_list_run_now_remove_happy(svc):
    job = svc.add_job("j1", "noop", "* * * * *")
    assert job["name"] == "j1"
    assert job["task"] == "noop"
    assert job["cron"] == "* * * * *"
    assert job["status"] == "scheduled"
    assert job["last_run"] is None and job["last_error"] is None and job["run_count"] == 0

    jobs = svc.list_jobs()
    assert [j["name"] for j in jobs] == ["j1"]

    outcome = svc.run_now("j1")
    assert outcome["status"] == "ok"
    assert outcome["result"] == "noop"

    rec = svc.list_jobs()[0]
    assert rec["status"] == "ok"
    assert rec["run_count"] == 1
    assert rec["last_run"] is not None
    assert rec["last_error"] is None

    removed = svc.remove_job("j1")
    assert removed == {"removed": "j1", "task": "noop"}
    assert svc.list_jobs() == []


def test_lazy_start(svc):
    assert svc._scheduler is None  # 延迟启动语义
    svc.add_job("j1", "noop", "* * * * *")
    assert svc._scheduler is not None
    assert svc._scheduler.running


def test_args_passed_as_kwargs(svc):
    svc.register_task("echo", lambda **kw: kw)
    svc.add_job("e", "echo", "* * * * *", args={"a": 1, "b": "x"})
    assert svc.run_now("e")["result"] == {"a": 1, "b": "x"}


# ------------------------------------------------------------------- errors


def test_duplicate_job_name_raises(svc):
    svc.add_job("dup", "noop", "* * * * *")
    with pytest.raises(ValueError, match="already exists"):
        svc.add_job("dup", "noop", "0 2 * * *")


def test_unknown_task_raises(svc):
    with pytest.raises(ValueError, match="unknown task"):
        svc.add_job("j", "ghost", "* * * * *")


def test_invalid_cron_raises(svc):
    with pytest.raises(ValueError):
        svc.add_job("j", "noop", "not a cron")
    # 失败后 registry 保持干净
    assert svc.list_jobs() == []


def test_args_must_be_dict(svc):
    with pytest.raises(TypeError, match="args must be a dict"):
        svc.add_job("j", "noop", "* * * * *", args=["not", "a", "dict"])  # type: ignore[arg-type]


def test_remove_unknown_raises(svc):
    with pytest.raises(ValueError, match="no such job"):
        svc.remove_job("ghost")


def test_run_now_unknown_raises(svc):
    with pytest.raises(ValueError, match="no such job"):
        svc.run_now("ghost")


def test_register_task_duplicate_rejected(svc):
    with pytest.raises(ValueError, match="already registered"):
        svc.register_task("noop", lambda: None)  # 内建 "noop"


def test_async_task_rejected(svc):
    async def afn():
        return 1

    with pytest.raises(ValueError, match="async"):
        svc.register_task("afn", afn)


def test_non_callable_task_rejected(svc):
    with pytest.raises(TypeError, match="callable"):
        svc.register_task("bad", 42)  # type: ignore[arg-type]


# ------------------------------------------------- task failure containment


def test_task_exception_records_last_error_and_schedules_continue(svc):
    def boom():
        raise RuntimeError("boom")

    svc.register_task("boom", boom)
    svc.add_job("b", "boom", "* * * * *")

    outcome = svc.run_now("b")
    assert outcome["status"] == "error"
    assert outcome["job"] == "b"
    assert "boom" in outcome["error"]

    rec = svc.list_jobs()[0]
    assert rec["status"] == "error"
    assert rec["last_error"] == "boom"
    assert rec["run_count"] == 1

    # 失败后 job 仍在 registry、可再次执行、list_jobs 正常
    outcome2 = svc.run_now("b")
    assert outcome2["status"] == "error"
    assert svc.list_jobs()[0]["run_count"] == 2
    assert svc.remove_job("b")["removed"] == "b"


def test_task_list_contains_noop(svc):
    assert svc.list_tasks() == ["noop"]
