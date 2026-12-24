"""Tests for the pf_price_alert_rules table + CRUD + management tools (P2 Task 3).

Data-layer tests use a tmp SQLite database via the same
``create_engine_from_settings`` + ``ensure_schema`` pattern as
``tests/portfolio/test_data.py``. Tool-layer tests use a ``_FakeRegistrar``
and a configured engine, mirroring ``tests/portfolio/test_tools.py``.
"""

import uuid
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from bawan.platform.config import DatabaseSettings
from bawan.platform.db import create_engine_from_settings, ensure_schema
from bawan.portfolio import tools_alerts
from bawan.portfolio.data import (
    METADATA,
    PF_PRICE_ALERT_RULES,
    add_price_alert_rule,
    list_price_alert_rules,
    remove_price_alert_rule,
)


@pytest.fixture
def factory(tmp_path):
    settings = DatabaseSettings(url=f"sqlite:///{tmp_path}/alerts.db", use_pooling=True)
    engine = create_engine_from_settings(settings)
    ensure_schema(engine, METADATA)
    return sessionmaker(bind=engine), engine


class _FakeRegistrar:
    def __init__(self):
        self.tools: dict[str, object] = {}

    def tool(self, name, *, annotations=None):
        def decorator(func):
            self.tools[name] = func
            return func

        return decorator


def _add(session, **overrides) -> dict:
    fields = {"symbol": "2330", "condition_type": "price_above", "threshold": "850"}
    fields.update(overrides)
    return add_price_alert_rule(session, **fields)


# -- data layer: CRUD --------------------------------------------------------


def test_add_returns_row_dict(factory):
    make_session, _engine = factory
    with make_session() as session:
        row = _add(session, note="突破前高")
    assert row["symbol"] == "2330"
    assert row["condition_type"] == "price_above"
    assert Decimal(str(row["threshold"])) == Decimal("850")
    assert row["enabled"] is True
    assert row["note"] == "突破前高"
    assert row["id"]


def test_add_rejects_unknown_condition_type(factory):
    make_session, _engine = factory
    with make_session() as session:
        with pytest.raises(ValueError, match="condition_type"):
            _add(session, condition_type="price_somewhere")


def test_add_rejects_non_numeric_symbol(factory):
    make_session, _engine = factory
    with make_session() as session:
        with pytest.raises(ValueError, match="symbol"):
            _add(session, symbol="233A")


def test_add_validates_threshold_per_condition_type(factory):
    make_session, _engine = factory
    with make_session() as session:
        # price_above/below: positive only
        with pytest.raises(ValueError, match="threshold"):
            _add(session, condition_type="price_above", threshold="-5")
        # change_pct_*: negatives allowed
        row = _add(session, condition_type="change_pct_below", threshold="-3.5")
        assert Decimal(str(row["threshold"])) == Decimal("-3.5")
        # volume_spike: >= 1
        with pytest.raises(ValueError, match="threshold"):
            _add(session, condition_type="volume_spike", threshold="0.5")
        row = _add(session, condition_type="volume_spike", threshold="2")
        assert Decimal(str(row["threshold"])) == Decimal("2")


def test_remove_existing_and_missing(factory):
    make_session, _engine = factory
    with make_session() as session:
        row = _add(session)
        session.commit()
    with make_session() as session:
        assert remove_price_alert_rule(session, row["id"]) is True
        session.commit()
    with make_session() as session:
        assert remove_price_alert_rule(session, row["id"]) is False
        assert list_price_alert_rules(session) == []


def test_list_filters_disabled(factory):
    make_session, _engine = factory
    with make_session() as session:
        _add(session, symbol="2317")
        _add(session, symbol="2454")
        session.commit()
    # toggle one rule off via the table directly
    with make_session() as session:
        row = session.execute(
            select(PF_PRICE_ALERT_RULES).where(PF_PRICE_ALERT_RULES.c.symbol == "2317")
        ).mappings().one()
        session.execute(
            PF_PRICE_ALERT_RULES.update()
            .where(PF_PRICE_ALERT_RULES.c.id == row["id"])
            .values(enabled=False)
        )
        session.commit()
    with make_session() as session:
        all_rules = list_price_alert_rules(session)
        enabled_only = list_price_alert_rules(session, enabled_only=True)
    assert {r["symbol"] for r in all_rules} == {"2317", "2454"}
    assert {r["symbol"] for r in enabled_only} == {"2454"}


# -- tool layer ---------------------------------------------------------------


def test_tools_register_three_names():
    registrar = _FakeRegistrar()
    tools_alerts.register(registrar)
    assert set(registrar.tools) == {
        "portfolio_price_alert_add",
        "portfolio_price_alert_remove",
        "portfolio_price_alert_list",
        "price_alert_check",  # P2 Task 4：同模組加掛 one-shot 掃描工具
    }


@pytest.fixture
def configured_tools(factory):
    _make_session, engine = factory
    tools_alerts.configure(engine)
    yield tools_alerts
    tools_alerts.reset()


def test_tool_add_list_remove_roundtrip(configured_tools):
    add = configured_tools.portfolio_price_alert_add
    listing = configured_tools.portfolio_price_alert_list
    remove = configured_tools.portfolio_price_alert_remove

    result = add(symbol="2330", condition_type="price_above", threshold=900.5)
    assert result["status"] == "success"
    rule_id = result["rule"]["id"]

    listed = listing()
    assert listed["status"] == "success"
    assert [r["id"] for r in listed["rules"]] == [rule_id]

    removed = remove(rule_id=rule_id)
    assert removed["status"] == "success"
    assert removed["removed"] is True


def test_tool_add_invalid_returns_error_dict(configured_tools):
    result = configured_tools.portfolio_price_alert_add(
        symbol="2330", condition_type="bogus", threshold=100
    )
    assert result["status"] == "error"
    assert "condition_type" in result["error"]


def test_tool_remove_missing_returns_error_dict(configured_tools):
    result = configured_tools.portfolio_price_alert_remove(rule_id=str(uuid.uuid4()))
    assert result["status"] == "error"


def test_tool_unconfigured_raises(configured_tools):
    configured_tools.reset()
    with pytest.raises(RuntimeError, match="configure"):
        configured_tools.portfolio_price_alert_list()
