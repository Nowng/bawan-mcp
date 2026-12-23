"""LedgerService CRUD + signature-dedup tests (design §B1).

Every test gets its own SQLite file engine; the service runs the journal-style
memoized `ensure_schema` on first use, so no DDL wiring is needed here.
"""

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from bawan.research_loop import db
from bawan.research_loop.service import LedgerService


@pytest.fixture
def engine(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'ledger.db'}")
    yield engine
    engine.dispose()


@pytest.fixture
async def service(engine):
    return LedgerService(engine)


def _count(engine, table) -> int:
    with Session(engine) as session:
        return session.execute(select(func.count()).select_from(table)).scalar_one()


def _experiment_payload(engine, experiment_id) -> dict:
    with Session(engine) as session:
        row = session.execute(
            select(db.RESEARCH_EXPERIMENTS).where(
                db.RESEARCH_EXPERIMENTS.c.id == experiment_id
            )
        ).one()
        return dict(row._mapping)


async def test_create_returns_id_and_not_duplicate(service, engine):
    result = await service.create(
        hypothesis="動能勝反轉",
        strategy="momentum",
        symbol="2330",
        start_date="2024-01-01",
        end_date="2024-06-30",
        parameters={"lookback": 20},
    )
    assert result["duplicate"] is False
    assert result["id"] >= 1
    assert _count(engine, db.RESEARCH_EXPERIMENTS) == 1


async def test_duplicate_signature_not_inserted(service, engine):
    kwargs = {
        "hypothesis": "h", "strategy": "s", "symbol": "2330",
        "start_date": "2024-01-01", "end_date": "2024-06-30",
        "parameters": {"lookback": 20},
    }
    first = await service.create(**kwargs)
    second = await service.create(**kwargs)
    assert second["duplicate"] is True
    assert second["existing_id"] == first["id"]
    assert _count(engine, db.RESEARCH_EXPERIMENTS) == 1


async def test_parameter_key_order_does_not_matter(service):
    first = await service.create(
        hypothesis="h", strategy="s", symbol="2330",
        parameters={"a": 1, "b": 2},
    )
    second = await service.create(
        hypothesis="h", strategy="s", symbol="2330",
        parameters={"b": 2, "a": 1},
    )
    assert second["duplicate"] is True
    assert second["existing_id"] == first["id"]


async def test_different_hypothesis_is_a_new_row(service, engine):
    await service.create(hypothesis="h1", strategy="s", symbol="2330")
    await service.create(hypothesis="h2", strategy="s", symbol="2330")
    assert _count(engine, db.RESEARCH_EXPERIMENTS) == 2


async def test_list_filters_and_limit(service):
    first = await service.create(hypothesis="h1", strategy="s", symbol="2330")
    await service.create(hypothesis="h2", strategy="m", symbol="2317")
    await service.create(hypothesis="h3", strategy="s", symbol="2454")
    await service.update(first["id"], status="running")

    assert [row["id"] for row in await service.list()] == [
        first["id"], 2, 3,
    ]  # insertion order (id asc)
    assert [row["id"] for row in await service.list(status="running")] == [first["id"]]
    assert [row["id"] for row in await service.list(symbol="2317")] == [2]
    assert [row["id"] for row in await service.list(limit=2)] == [first["id"], 2]
    assert await service.list(status="nonexistent") == []


async def test_list_rows_are_json_friendly_dicts(service):
    created = await service.create(
        hypothesis="h", strategy="s", symbol="2330",
        parameters={"lookback": 20},
    )
    row = (await service.list())[0]
    assert row["id"] == created["id"]
    assert row["parameters"] == {"lookback": 20}
    assert row["status"] == "proposed"
    assert isinstance(row["created_at"], str)
    assert isinstance(row["updated_at"], str)


async def test_update_status_and_notes(service):
    created = await service.create(hypothesis="h", strategy="s", symbol="2330")
    updated = await service.update(created["id"], status="running", notes="開跑")
    assert updated is not None
    assert updated["status"] == "running"
    assert updated["notes"] == "開跑"


async def test_update_missing_experiment_returns_none(service):
    assert await service.update(999, status="running") is None


async def test_record_finding_links_experiment(service, engine):
    created = await service.create(hypothesis="h", strategy="s", symbol="2330")
    finding = await service.record_finding(
        created["id"], kind="factor_evaluation", content="IC=0.03",
        metrics={"ic": 0.03},
    )
    assert finding is not None
    assert finding["experiment_id"] == created["id"]
    assert finding["kind"] == "factor_evaluation"
    assert finding["metrics"] == {"ic": 0.03}
    assert _count(engine, db.RESEARCH_FINDINGS) == 1


async def test_record_finding_missing_experiment_returns_none(service):
    assert await service.record_finding(999, kind="other", content="x") is None


async def test_get_summary_counts(service):
    first = await service.create(hypothesis="h1", strategy="s", symbol="2330")
    await service.create(hypothesis="h2", strategy="s", symbol="2330")
    await service.update(first["id"], status="completed")
    await service.record_finding(first["id"], kind="other", content="done")

    summary = await service.get_summary()
    assert summary["experiments"] == 2
    assert summary["by_status"] == {"proposed": 1, "completed": 1}
    assert summary["findings"] == 1
