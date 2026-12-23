"""Tests for maverick.portfolio.data.

Persistence layer: stores what the ledger computed, no math. Uses a tmp
SQLite database per test (via `platform.db.create_engine_from_settings` +
`ensure_schema`), matching the pattern in `tests/market_data/test_data.py`.
"""

import uuid
from datetime import UTC, date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

import pytest
from sqlalchemy import Numeric, func, insert, inspect, select
from sqlalchemy import delete as sa_delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from bawan.platform.config import DatabaseSettings
from bawan.platform.db import (
    create_engine_from_settings,
    ensure_schema,
    session_scope,
)
from bawan.portfolio.data import (  # noqa: F401
    METADATA,
    PF_PORTFOLIOS,
    PF_POSITIONS,
    PF_RISK_ALERTS,
    PF_RISK_SNAPSHOTS,
    clear_positions,
    delete_position,
    get_or_create_portfolio,
    read_positions,
    upsert_position,
)
from bawan.portfolio.ledger import add_shares, remove_shares
from bawan.portfolio.types import (
    COST_SCALE,
    SHARES_SCALE,
    PositionPayload,
    RiskAlert,
    RiskDashboard,
)


@pytest.fixture
def factory(tmp_path):
    settings = DatabaseSettings(url=f"sqlite:///{tmp_path}/portfolio.db", use_pooling=True)
    engine = create_engine_from_settings(settings)
    ensure_schema(engine, METADATA)
    return sessionmaker(bind=engine)


def _position(**overrides) -> PositionPayload:
    fields: dict[str, Any] = {
        "ticker": "AAPL",
        "shares": Decimal("10.12345678"),
        "average_cost_basis": Decimal("105.0001"),
        "total_cost": Decimal("1062.7259"),
        "purchase_date": "2026-01-15T00:00:00+00:00",
        "notes": "Long-term hold",
    }
    fields.update(overrides)
    return PositionPayload(**fields)


# -- get_or_create_portfolio -------------------------------------------------


def test_get_or_create_portfolio_creates_new_row(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")

    assert isinstance(portfolio_id, uuid.UUID)

    with session_scope(factory) as session:
        count = session.execute(select(func.count()).select_from(PF_PORTFOLIOS)).scalar_one()
    assert count == 1


def test_get_or_create_portfolio_is_idempotent(factory):
    with session_scope(factory) as session:
        first_id = get_or_create_portfolio(session, "default", "My Portfolio")
    with session_scope(factory) as session:
        second_id = get_or_create_portfolio(session, "default", "My Portfolio")

    assert first_id == second_id

    with session_scope(factory) as session:
        count = session.execute(select(func.count()).select_from(PF_PORTFOLIOS)).scalar_one()
    assert count == 1


def test_get_or_create_portfolio_distinguishes_by_user_id(factory):
    with session_scope(factory) as session:
        alice_id = get_or_create_portfolio(session, "alice", "My Portfolio")
    with session_scope(factory) as session:
        bob_id = get_or_create_portfolio(session, "bob", "My Portfolio")

    assert alice_id != bob_id


def test_get_or_create_portfolio_distinguishes_by_name(factory):
    with session_scope(factory) as session:
        default_id = get_or_create_portfolio(session, "default", "My Portfolio")
    with session_scope(factory) as session:
        trading_id = get_or_create_portfolio(session, "default", "Trading Account")

    assert default_id != trading_id


def test_get_or_create_portfolio_enforces_user_name_uniqueness(factory):
    """The (user_id, name) unique constraint holds even bypassing get_or_create."""
    with session_scope(factory) as session:
        session.execute(insert(PF_PORTFOLIOS).values(user_id="default", name="Dup"))

    with pytest.raises(IntegrityError):
        with session_scope(factory) as session:
            session.execute(insert(PF_PORTFOLIOS).values(user_id="default", name="Dup"))


# -- Decimal round-trip exactness --------------------------------------------


def test_upsert_then_read_preserves_decimal_shares_exactly(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(
            session,
            portfolio_id,
            _position(shares=Decimal("10.12345678"), average_cost_basis=Decimal("105.0001")),
        )

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    assert len(positions) == 1
    assert positions[0].shares == Decimal("10.12345678")
    assert str(positions[0].shares) == "10.12345678"
    assert positions[0].average_cost_basis == Decimal("105.0001")
    assert str(positions[0].average_cost_basis) == "105.0001"


def test_upsert_then_read_preserves_total_cost_exactly(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(total_cost=Decimal("1062.7259")))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    assert positions[0].total_cost == Decimal("1062.7259")


# -- storage scale --------------------------------------------------------------

_LEDGER_DATE = "2026-01-15T00:00:00+00:00"


def _column_scale(column_name: str) -> int | None:
    column_type = PF_POSITIONS.c[column_name].type
    assert isinstance(column_type, Numeric)
    return column_type.scale


def test_column_scales_match_the_ledger_scales():
    assert _column_scale("shares") == SHARES_SCALE
    assert _column_scale("average_cost_basis") == COST_SCALE
    assert _column_scale("total_cost") == COST_SCALE


def test_sqlite_save_and_load_returns_the_ledger_values(factory):
    """Open, merge, and partly sell one position the way the service does
    (read, apply the ledger, upsert), from unbounded inputs. Every load
    equals the payload the ledger returned."""
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")

    def save_and_load(position: PositionPayload) -> PositionPayload:
        with session_scope(factory) as session:
            upsert_position(session, portfolio_id, position)
        with session_scope(factory) as session:
            [loaded] = read_positions(session, portfolio_id)
        return loaded

    opened = add_shares(
        None, "AAPL", Decimal("0.3333333333333333"), Decimal("123.45678"), _LEDGER_DATE
    )
    loaded = save_and_load(opened)
    assert loaded == opened

    merged = add_shares(
        loaded, "AAPL", Decimal("0.6666666666666667"), Decimal("98.76543"), _LEDGER_DATE
    )
    loaded = save_and_load(merged)
    assert loaded == merged

    sold, _ = remove_shares(loaded, Decimal("0.3333333333333333"))
    assert sold is not None
    assert save_and_load(sold) == sold


def test_sqlite_reads_total_cost_at_four_places_without_float_noise(factory):
    # SQLite has no decimal type: SQLAlchemy binds a float and formats it back
    # at the column's scale. Keep COST_SCALE at 4: at 12 places this value
    # would read back as 12345.678900000001.
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(total_cost=Decimal("12345.6789")))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    assert str(positions[0].total_cost) == "12345.6789"


def test_upsert_then_read_preserves_sector(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(sector="Technology"))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    assert positions[0].sector == "Technology"


def test_read_positions_maps_null_sector_to_none(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(sector=None))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    assert positions[0].sector is None


# -- read_positions -----------------------------------------------------------


def test_read_positions_returns_empty_list_for_new_portfolio(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    assert positions == []


def test_read_positions_returns_all_positions_for_portfolio(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(ticker="AAPL"))
        upsert_position(session, portfolio_id, _position(ticker="MSFT"))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    tickers = {p.ticker for p in positions}
    assert tickers == {"AAPL", "MSFT"}


def test_read_positions_only_returns_positions_for_that_portfolio(factory):
    with session_scope(factory) as session:
        portfolio_a = get_or_create_portfolio(session, "default", "Portfolio A")
        portfolio_b = get_or_create_portfolio(session, "default", "Portfolio B")
        upsert_position(session, portfolio_a, _position(ticker="AAPL"))
        upsert_position(session, portfolio_b, _position(ticker="MSFT"))

    with session_scope(factory) as session:
        positions_a = read_positions(session, portfolio_a)

    assert len(positions_a) == 1
    assert positions_a[0].ticker == "AAPL"


def test_read_positions_preserves_notes(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(notes="Core holding"))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    assert positions[0].notes == "Core holding"


def test_read_positions_preserves_none_notes(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(notes=None))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    assert positions[0].notes is None


# -- upsert_position: insert then update, no dupes ---------------------------


def test_upsert_position_inserts_new_ticker(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(ticker="AAPL"))

    with session_scope(factory) as session:
        count = session.execute(select(func.count()).select_from(PF_POSITIONS)).scalar_one()
    assert count == 1


def test_upsert_position_updates_existing_ticker_without_duplicating(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(ticker="AAPL", shares=Decimal("10")))

    with session_scope(factory) as session:
        upsert_position(session, portfolio_id, _position(ticker="AAPL", shares=Decimal("20")))

    with session_scope(factory) as session:
        count = session.execute(select(func.count()).select_from(PF_POSITIONS)).scalar_one()
        positions = read_positions(session, portfolio_id)

    assert count == 1
    assert len(positions) == 1
    assert positions[0].shares == Decimal("20")


def test_upsert_position_distinguishes_tickers_across_portfolios(factory):
    with session_scope(factory) as session:
        portfolio_a = get_or_create_portfolio(session, "default", "Portfolio A")
        portfolio_b = get_or_create_portfolio(session, "default", "Portfolio B")
        upsert_position(session, portfolio_a, _position(ticker="AAPL", shares=Decimal("10")))
        upsert_position(session, portfolio_b, _position(ticker="AAPL", shares=Decimal("99")))

    with session_scope(factory) as session:
        positions_a = read_positions(session, portfolio_a)
        positions_b = read_positions(session, portfolio_b)

    assert positions_a[0].shares == Decimal("10")
    assert positions_b[0].shares == Decimal("99")


# -- delete_position ------------------------------------------------------


def test_delete_position_returns_true_and_removes_row(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(ticker="AAPL"))

    with session_scope(factory) as session:
        deleted = delete_position(session, portfolio_id, "AAPL")

    assert deleted is True

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)
    assert positions == []


def test_delete_position_returns_false_when_not_found(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")

    with session_scope(factory) as session:
        deleted = delete_position(session, portfolio_id, "NOPE")

    assert deleted is False


def test_delete_position_only_removes_from_target_portfolio(factory):
    with session_scope(factory) as session:
        portfolio_a = get_or_create_portfolio(session, "default", "Portfolio A")
        portfolio_b = get_or_create_portfolio(session, "default", "Portfolio B")
        upsert_position(session, portfolio_a, _position(ticker="AAPL"))
        upsert_position(session, portfolio_b, _position(ticker="AAPL"))

    with session_scope(factory) as session:
        delete_position(session, portfolio_a, "AAPL")

    with session_scope(factory) as session:
        positions_a = read_positions(session, portfolio_a)
        positions_b = read_positions(session, portfolio_b)

    assert positions_a == []
    assert len(positions_b) == 1


# -- clear_positions --------------------------------------------------------


def test_clear_positions_returns_count_and_removes_all(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(ticker="AAPL"))
        upsert_position(session, portfolio_id, _position(ticker="MSFT"))

    with session_scope(factory) as session:
        cleared = clear_positions(session, portfolio_id)

    assert cleared == 2

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)
    assert positions == []


def test_clear_positions_returns_zero_for_empty_portfolio(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")

    with session_scope(factory) as session:
        cleared = clear_positions(session, portfolio_id)

    assert cleared == 0


def test_clear_positions_only_clears_target_portfolio(factory):
    with session_scope(factory) as session:
        portfolio_a = get_or_create_portfolio(session, "default", "Portfolio A")
        portfolio_b = get_or_create_portfolio(session, "default", "Portfolio B")
        upsert_position(session, portfolio_a, _position(ticker="AAPL"))
        upsert_position(session, portfolio_b, _position(ticker="MSFT"))

    with session_scope(factory) as session:
        clear_positions(session, portfolio_a)

    with session_scope(factory) as session:
        positions_b = read_positions(session, portfolio_b)
    assert len(positions_b) == 1


# -- cascade delete -----------------------------------------------------------


def test_deleting_portfolio_row_cascades_to_positions(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(ticker="AAPL"))
        upsert_position(session, portfolio_id, _position(ticker="MSFT"))

    with session_scope(factory) as session:
        session.execute(sa_delete(PF_PORTFOLIOS).where(PF_PORTFOLIOS.c.id == portfolio_id))

    with session_scope(factory) as session:
        remaining = session.execute(
            select(func.count())
            .select_from(PF_POSITIONS)
            .where(PF_POSITIONS.c.portfolio_id == portfolio_id)
        ).scalar_one()

    assert remaining == 0


# -- tz-aware purchase_date round-trip ----------------------------------------


def test_purchase_date_round_trips_as_the_same_instant_utc(factory):
    original = datetime(2026, 1, 15, 12, 30, 0, tzinfo=UTC)
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(purchase_date=original.isoformat()))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    round_tripped = datetime.fromisoformat(positions[0].purchase_date)
    assert round_tripped.tzinfo is not None
    assert round_tripped == original


def test_purchase_date_round_trips_the_same_instant_for_non_utc_offset(factory):
    # -04:00 offset: exercises actual tz normalization, not just a UTC passthrough.
    original = datetime(2026, 7, 19, 12, 30, 0, tzinfo=timezone(timedelta(hours=-4)))
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "My Portfolio")
        upsert_position(session, portfolio_id, _position(purchase_date=original.isoformat()))

    with session_scope(factory) as session:
        positions = read_positions(session, portfolio_id)

    round_tripped = datetime.fromisoformat(positions[0].purchase_date)
    assert round_tripped.tzinfo is not None
    assert round_tripped == original


# -- empty states ---------------------------------------------------------


def test_delete_position_on_portfolio_with_no_positions_returns_false(factory):
    with session_scope(factory) as session:
        portfolio_id = get_or_create_portfolio(session, "default", "Empty")

    with session_scope(factory) as session:
        assert delete_position(session, portfolio_id, "AAPL") is False


def test_first_portfolio_creation_rolls_back_with_outer_transaction(factory):
    with pytest.raises(ValueError, match="abort"):
        with session_scope(factory) as session:
            get_or_create_portfolio(session, "default", "Rolled back")
            raise ValueError("abort")
    with session_scope(factory) as session:
        assert session.execute(select(PF_PORTFOLIOS)).all() == []


# -- risk tables (Task 2) ------------------------------------------------------


def test_risk_tables_registered(factory):
    inspector = inspect(factory.kw["bind"])
    tables = set(inspector.get_table_names())
    assert "pf_risk_snapshots" in tables
    assert "pf_risk_alerts" in tables


def test_pf_risk_alerts_unique_constraint(factory):
    inspector = inspect(factory.kw["bind"])
    uniques = {tuple(u["column_names"]) for u in inspector.get_unique_constraints("pf_risk_alerts")}
    assert ("portfolio_id", "alert_type", "target_key", "alert_date") in uniques


def test_pf_risk_snapshots_columns(factory):
    inspector = inspect(factory.kw["bind"])
    cols = {c["name"] for c in inspector.get_columns("pf_risk_snapshots")}
    expected = {
        "id",
        "portfolio_id",
        "captured_at",
        "total_value",
        "max_sector_pct",
        "portfolio_var_95",
        "portfolio_var_99",
        "total_pnl",
        "position_count",
        "sector_concentration",
    }
    assert expected == cols


# -- risk CRUD helpers (Task 3) ------------------------------------------------


def _create_portfolio(session) -> uuid.UUID:
    return get_or_create_portfolio(session, "default", "test")


def _snapshot(**overrides):
    base = {
        "total_value": 10000.0,
        "sector_concentration": {"Technology": 0.5, "Finance": 0.5},
        "max_sector_pct": 0.5,
        "portfolio_var_95": 100.0,
        "portfolio_var_99": 180.0,
        "total_pnl": 250.0,
        "position_count": 2,
    }
    base.update(overrides)
    return RiskDashboard(**base)


def _alert(alert_type="concentration", severity="warning", target="Technology", **details):
    return RiskAlert(
        alert_type=alert_type,
        severity=severity,
        message=f"msg {target} {severity}",
        details=details or {"sector": target},
    )


def test_insert_risk_snapshot_roundtrip(factory):
    from bawan.portfolio.data import insert_risk_snapshot

    with factory() as session:
        pid = _create_portfolio(session)  # 用既有 helper 建 portfolio,取 id
        snap_id = insert_risk_snapshot(session, pid, _snapshot())
        session.commit()
        row = session.execute(select(PF_RISK_SNAPSHOTS)).mappings().one()
    assert str(row["id"]) == str(snap_id)
    assert float(row["total_value"]) == 10000.0
    assert row["sector_concentration"] == {"Technology": 0.5, "Finance": 0.5}
    assert row["position_count"] == 2


def test_upsert_risk_alerts_insert_then_update(factory):
    from bawan.portfolio.data import upsert_risk_alerts

    with factory() as session:
        pid = _create_portfolio(session)
        day = date(2026, 12, 23)
        upserted, deduped = upsert_risk_alerts(session, pid, [_alert(severity="warning")], day)
        session.commit()
        assert upserted == 1 and deduped == 0
        # 同日同 key 再 upsert → 更新不新增
        upserted2, deduped2 = upsert_risk_alerts(session, pid, [_alert(severity="critical")], day)
        session.commit()
        assert upserted2 == 0 and deduped2 == 1
        rows = session.execute(select(PF_RISK_ALERTS)).mappings().all()
        assert len(rows) == 1
        assert rows[0]["severity"] == "critical"


def test_upsert_risk_alerts_ack_reset_only_on_escalation(factory):
    from bawan.portfolio.data import upsert_risk_alerts

    with factory() as session:
        pid = _create_portfolio(session)
        day = date(2026, 12, 23)
        upsert_risk_alerts(session, pid, [_alert(severity="warning")], day)
        # 手動 ack
        from bawan.portfolio.data import acknowledge_alert

        row_id = session.execute(select(PF_RISK_ALERTS.c.id)).scalar_one()
        acknowledge_alert(session, row_id, "reviewer")
        session.commit()
        # warning→warning 再 upsert:ack 保持
        upsert_risk_alerts(session, pid, [_alert(severity="warning")], day)
        session.commit()
        rec = session.execute(select(PF_RISK_ALERTS)).mappings().one()
        assert rec["acknowledged_at"] is not None
        # warning→critical 升級:ack 重置為 NULL
        upsert_risk_alerts(session, pid, [_alert(severity="critical")], day)
        session.commit()
        rec = session.execute(select(PF_RISK_ALERTS)).mappings().one()
        assert rec["acknowledged_at"] is None
        assert rec["acknowledged_by"] is None


def test_list_alert_history_filters(factory):
    from bawan.portfolio.data import list_alert_history, upsert_risk_alerts

    with factory() as session:
        pid = _create_portfolio(session)
        upsert_risk_alerts(session, pid, [_alert(alert_type="concentration")], date(2026, 12, 23))
        upsert_risk_alerts(
            session,
            pid,
            [_alert(alert_type="drawdown", target="AAPL", ticker="AAPL")],
            date(2026, 12, 22),
        )
        session.commit()
        all_rows = list_alert_history(session, portfolio_id=pid)
        assert len(all_rows) == 2
        only_23 = list_alert_history(session, portfolio_id=pid, date_from=date(2026, 12, 23))
        assert len(only_23) == 1
        only_conc = list_alert_history(session, portfolio_id=pid, alert_type="concentration")
        assert len(only_conc) == 1


def test_acknowledge_alert_sets_fields(factory):
    from bawan.portfolio.data import acknowledge_alert, upsert_risk_alerts

    with factory() as session:
        pid = _create_portfolio(session)
        upsert_risk_alerts(session, pid, [_alert()], date(2026, 12, 23))
        row_id = session.execute(select(PF_RISK_ALERTS.c.id)).scalar_one()
        rec = acknowledge_alert(session, row_id, "reviewer")
        session.commit()
        assert rec is not None
        assert rec.acknowledged_by == "reviewer"
        assert rec.acknowledged_at is not None
        # 不存在的 id → None
        import uuid as _uuid

        assert acknowledge_alert(session, _uuid.uuid4(), "x") is None
