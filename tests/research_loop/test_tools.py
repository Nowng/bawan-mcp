"""Tool-call contracts for the four `research_loop_*` tools (design §B1).

Same error contract as the rest of the repo: every tool catches its own
exceptions and returns ``{"status": "error", "error": str(exc)}``.
"""

import pytest
from sqlalchemy import create_engine

from bawan.research_loop import tools
from bawan.research_loop.service import LedgerService


@pytest.fixture
async def service(tmp_path):
    return LedgerService(create_engine(f"sqlite:///{tmp_path / 'ledger.db'}"))


@pytest.fixture
def configured(service):
    tools.configure(service)
    yield
    tools.configure(None)


async def test_create_experiment_tool_success_and_duplicate(configured):
    result = await tools.research_loop_create_experiment(
        hypothesis="h", strategy="momentum", symbol="2330",
        start_date="2024-01-01", end_date="2024-06-30",
        parameters={"lookback": 20},
    )
    assert result["status"] == "success"
    assert result["duplicate"] is False
    assert "id" in result

    again = await tools.research_loop_create_experiment(
        hypothesis="h", strategy="momentum", symbol="2330",
        start_date="2024-01-01", end_date="2024-06-30",
        parameters={"lookback": 20},
    )
    assert again["status"] == "success"
    assert again["duplicate"] is True
    assert again["existing_id"] == result["id"]


async def test_list_experiments_tool(configured):
    await tools.research_loop_create_experiment(hypothesis="h", strategy="s", symbol="2330")
    result = await tools.research_loop_list_experiments()
    assert result["status"] == "success"
    assert result["count"] == 1
    assert isinstance(result["experiments"], list)


async def test_update_experiment_tool(configured):
    created = await tools.research_loop_create_experiment(
        hypothesis="h", strategy="s", symbol="2330",
    )
    result = await tools.research_loop_update_experiment(
        created["id"], status="running", notes="開跑",
    )
    assert result["status"] == "success"
    assert result["experiment"]["status"] == "running"

    missing = await tools.research_loop_update_experiment(999, status="running")
    assert missing["status"] == "error"


async def test_record_finding_tool(configured):
    created = await tools.research_loop_create_experiment(
        hypothesis="h", strategy="s", symbol="2330",
    )
    result = await tools.research_loop_record_finding(
        created["id"], kind="factor_evaluation", content="IC=0.03",
        metrics={"ic": 0.03},
    )
    assert result["status"] == "success"
    assert result["finding"]["kind"] == "factor_evaluation"

    missing = await tools.research_loop_record_finding(
        999, kind="other", content="x",
    )
    assert missing["status"] == "error"


async def test_error_contract_when_unconfigured():
    tools.configure(None)
    result = await tools.research_loop_create_experiment(
        hypothesis="h", strategy="s", symbol="2330",
    )
    assert result["status"] == "error"
    assert "configure" in result["error"]
