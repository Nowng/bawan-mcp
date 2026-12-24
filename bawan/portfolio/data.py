"""Persistent portfolio storage. Third layer (sibling of ledger): imports config and types.

No math lives here -- these functions store and retrieve exactly what the
ledger computed. Two conventions worth calling out:

* Decimal precision: the ledger rounds every position to `SHARES_SCALE`
  and `COST_SCALE` (`types.py`), and the columns below declare the same
  scales, so a write-then-read returns what the ledger computed. The
  `Decimal(str(...))` wrapping here does not set precision; the backend
  does. Postgres binds and returns `Decimal` natively and stores NUMERIC
  exactly. SQLite has no decimal type: SQLAlchemy binds a float and reads it
  back formatted to the column's scale. That is exact up to 15 significant
  digits (shares below 10,000,000; costs below 100,000,000,000). Do not
  widen a scale for SQLite: a 12-place read of a float shows noise
  (12345.6789 reads back as 12345.678900000001).
* `purchase_date` is an opaque ISO 8601 string on `PositionPayload` (see
  `ledger.py`), but the column is a real `DateTime(timezone=True)`. SQLite
  drops tzinfo on read, so writes
  normalize to UTC first and reads reattach UTC tzinfo. That preserves the
  exact instant (`==` on aware datetimes is offset-independent) but not the
  original UTC offset's string form.

`pf_positions.portfolio_id`'s `ON DELETE CASCADE` relies on SQLite FK
enforcement being turned on for the engine in use -- that's a platform-seam
concern (`maverick.platform.db.create_engine_from_settings`), not this
module's; see its docstring for the policy.

Ports `maverick/portfolio/data.py` verbatim (spec node `bawan.portfolio.data`).
Import adaptations per `bawan/p3b-porting-contract.md` §1; all other lines identical.
"""

import re
import uuid
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from typing import cast

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    CursorResult,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    Text,
    UniqueConstraint,
    Uuid,
    delete,
    insert,
    select,
    update,
)
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from bawan.portfolio.types import (
    COST_SCALE,
    SHARES_SCALE,
    PositionPayload,
    RiskAlert,
    RiskAlertRecord,
    RiskDashboard,
)

METADATA = MetaData()

PF_PORTFOLIOS = Table(
    "pf_portfolios",
    METADATA,
    Column("id", Uuid, primary_key=True, default=uuid.uuid4),
    Column("user_id", String(100), nullable=False, index=True),
    Column("name", String(200), nullable=False),
    UniqueConstraint("user_id", "name", name="pf_portfolios_user_name_unique"),
)

PF_POSITIONS = Table(
    "pf_positions",
    METADATA,
    Column("id", Uuid, primary_key=True, default=uuid.uuid4),
    Column(
        "portfolio_id",
        Uuid,
        ForeignKey("pf_portfolios.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    ),
    Column("ticker", String(20), nullable=False, index=True),
    Column("shares", Numeric(20, SHARES_SCALE), nullable=False),
    Column("average_cost_basis", Numeric(12, COST_SCALE), nullable=False),
    Column("total_cost", Numeric(20, COST_SCALE), nullable=False),
    Column("purchase_date", DateTime(timezone=True), nullable=False),
    Column("notes", Text, nullable=True),
    Column("sector", String(100), nullable=True),
    UniqueConstraint("portfolio_id", "ticker", name="pf_positions_portfolio_ticker_unique"),
)

PF_RISK_SNAPSHOTS = Table(
    "pf_risk_snapshots",
    METADATA,
    Column("id", Uuid, primary_key=True, default=uuid.uuid4),
    Column(
        "portfolio_id",
        Uuid,
        ForeignKey("pf_portfolios.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    ),
    Column("captured_at", DateTime(timezone=True), nullable=False, index=True),
    Column("total_value", Numeric(20, 4), nullable=False),
    Column("max_sector_pct", Numeric(8, 4), nullable=False),
    Column("portfolio_var_95", Numeric(20, 4), nullable=False),
    Column("portfolio_var_99", Numeric(20, 4), nullable=False),
    Column("total_pnl", Numeric(20, 4), nullable=False),
    Column("position_count", Integer, nullable=False),
    Column("sector_concentration", JSON, nullable=False),
)

PF_RISK_ALERTS = Table(
    "pf_risk_alerts",
    METADATA,
    Column("id", Uuid, primary_key=True, default=uuid.uuid4),
    Column(
        "portfolio_id",
        Uuid,
        ForeignKey("pf_portfolios.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    ),
    Column("alert_type", String(50), nullable=False),
    Column("target_key", String(100), nullable=False, server_default="portfolio"),
    Column("alert_date", Date, nullable=False),
    Column("severity", String(20), nullable=False),
    Column("message", Text, nullable=False),
    Column("details", JSON, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("updated_at", DateTime(timezone=True), nullable=False),
    Column("acknowledged_at", DateTime(timezone=True), nullable=True),
    Column("acknowledged_by", String(100), nullable=True),
    UniqueConstraint(
        "portfolio_id",
        "alert_type",
        "target_key",
        "alert_date",
        name="uq_pf_risk_alerts_daily",
    ),
)


def find_portfolio_id(session: Session, user_id: str, name: str) -> uuid.UUID | None:
    return session.execute(
        select(PF_PORTFOLIOS.c.id).where(
            PF_PORTFOLIOS.c.user_id == user_id, PF_PORTFOLIOS.c.name == name
        )
    ).scalar_one_or_none()


def get_or_create_portfolio(session: Session, user_id: str, name: str) -> uuid.UUID:
    """Return the ``pf_portfolios`` row id for ``(user_id, name)``, creating it if absent.

    Idempotent: repeat calls with the same pair return the same id and never
    create a duplicate row (the unique constraint enforces this even under a
    concurrent first-create race). Native conflict handling keeps insertion in
    the outer transaction, including on SQLite's legacy transaction driver.
    """
    portfolio_id = find_portfolio_id(session, user_id, name)
    if portfolio_id is not None:
        return portfolio_id

    dialect = session.get_bind().dialect.name
    if dialect in {"sqlite", "postgresql"}:
        insert_portfolio = sqlite_insert if dialect == "sqlite" else pg_insert
        session.execute(
            insert_portfolio(PF_PORTFOLIOS)
            .values(user_id=user_id, name=name)
            .on_conflict_do_nothing(index_elements=["user_id", "name"])
        )
    else:
        try:
            with session.begin_nested():
                session.execute(insert(PF_PORTFOLIOS).values(user_id=user_id, name=name))
        except IntegrityError:
            if find_portfolio_id(session, user_id, name) is None:
                raise

    portfolio_id = find_portfolio_id(session, user_id, name)
    if portfolio_id is None:
        raise RuntimeError(f"Failed to create or find portfolio row for ({user_id!r}, {name!r})")
    return portfolio_id


def lock_portfolio(session: Session, user_id: str, name: str) -> uuid.UUID:
    """Lock the parent row before any position reads until commit/rollback.

    PostgreSQL serializes all position mutations with this row lock. SQLite
    ignores FOR UPDATE and relies on session_scope(sqlite_immediate=True).
    """
    portfolio_id = get_or_create_portfolio(session, user_id, name)
    return session.execute(
        select(PF_PORTFOLIOS.c.id).where(PF_PORTFOLIOS.c.id == portfolio_id).with_for_update()
    ).scalar_one()


def _purchase_date_to_datetime(value: str) -> datetime:
    """Parse `PositionPayload.purchase_date` and normalize to UTC-aware."""
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def _datetime_to_purchase_date(value: datetime) -> str:
    """Inverse of `_purchase_date_to_datetime`: reattach UTC tzinfo and format.

    SQLite drops tzinfo on read (the DBAPI returns a naive datetime), but the
    stored value was normalized to UTC on write, so reattaching UTC here is
    correct rather than assumed.
    """
    aware = value if value.tzinfo is not None else value.replace(tzinfo=UTC)
    return aware.isoformat()


def _position_values(position: PositionPayload) -> dict[str, object]:
    return {
        "ticker": position.ticker,
        "shares": Decimal(str(position.shares)),
        "average_cost_basis": Decimal(str(position.average_cost_basis)),
        "total_cost": Decimal(str(position.total_cost)),
        "purchase_date": _purchase_date_to_datetime(position.purchase_date),
        "notes": position.notes,
        "sector": position.sector,
    }


def _row_to_position(row) -> PositionPayload:
    return PositionPayload(
        ticker=row.ticker,
        shares=Decimal(str(row.shares)),
        average_cost_basis=Decimal(str(row.average_cost_basis)),
        total_cost=Decimal(str(row.total_cost)),
        purchase_date=_datetime_to_purchase_date(row.purchase_date),
        notes=row.notes,
        sector=row.sector,
    )


def read_positions(session: Session, portfolio_id: uuid.UUID) -> list[PositionPayload]:
    """Return every position for ``portfolio_id``, ordered by ticker."""
    rows = session.execute(
        select(PF_POSITIONS)
        .where(PF_POSITIONS.c.portfolio_id == portfolio_id)
        .order_by(PF_POSITIONS.c.ticker)
    ).all()
    return [_row_to_position(row) for row in rows]


def upsert_position(session: Session, portfolio_id: uuid.UUID, position: PositionPayload) -> None:
    """Insert ``position`` for ``portfolio_id``, or update it if that ticker
    already exists in the portfolio (no duplicate rows)."""
    existing_id = session.execute(
        select(PF_POSITIONS.c.id).where(
            PF_POSITIONS.c.portfolio_id == portfolio_id,
            PF_POSITIONS.c.ticker == position.ticker,
        )
    ).scalar_one_or_none()

    values = _position_values(position)
    if existing_id is None:
        session.execute(insert(PF_POSITIONS).values(portfolio_id=portfolio_id, **values))
    else:
        session.execute(
            update(PF_POSITIONS).where(PF_POSITIONS.c.id == existing_id).values(**values)
        )


def delete_position(session: Session, portfolio_id: uuid.UUID, ticker: str) -> bool:
    """Delete the position for ``ticker`` in ``portfolio_id``. Returns whether a row was removed."""
    result = cast(
        CursorResult,
        session.execute(
            delete(PF_POSITIONS).where(
                PF_POSITIONS.c.portfolio_id == portfolio_id,
                PF_POSITIONS.c.ticker == ticker,
            )
        ),
    )
    return result.rowcount > 0


def clear_positions(session: Session, portfolio_id: uuid.UUID) -> int:
    """Delete every position in ``portfolio_id``. Returns the count removed."""
    result = cast(
        CursorResult,
        session.execute(delete(PF_POSITIONS).where(PF_POSITIONS.c.portfolio_id == portfolio_id)),
    )
    return result.rowcount


def _extract_target_key(details: dict) -> str:
    """Derive a dedup target key from alert details; fall back to 'portfolio'."""
    for key in ("ticker", "sector", "position_id"):
        value = details.get(key)
        if value:
            return str(value)
    return "portfolio"


def insert_risk_snapshot(
    session: Session, portfolio_id: uuid.UUID, snapshot: RiskDashboard
) -> uuid.UUID:
    snapshot_id = uuid.uuid4()
    now = datetime.now(UTC)
    session.execute(
        insert(PF_RISK_SNAPSHOTS).values(
            id=snapshot_id,
            portfolio_id=portfolio_id,
            captured_at=now,
            total_value=snapshot.total_value,
            max_sector_pct=snapshot.max_sector_pct,
            portfolio_var_95=snapshot.portfolio_var_95,
            portfolio_var_99=snapshot.portfolio_var_99,
            total_pnl=snapshot.total_pnl,
            position_count=snapshot.position_count,
            sector_concentration=snapshot.sector_concentration,
        )
    )
    return snapshot_id


def upsert_risk_alerts(
    session: Session,
    portfolio_id: uuid.UUID,
    alerts: list[RiskAlert],
    alert_date: date,
) -> tuple[int, int]:
    """Returns (upserted, deduped) counts. Ack is reset only on warning→critical."""
    now = datetime.now(UTC)
    upserted = 0
    deduped = 0
    for alert in alerts:
        target_key = _extract_target_key(alert.details)[:100]
        existing = (
            session.execute(
                select(PF_RISK_ALERTS).where(
                    PF_RISK_ALERTS.c.portfolio_id == portfolio_id,
                    PF_RISK_ALERTS.c.alert_type == alert.alert_type,
                    PF_RISK_ALERTS.c.target_key == target_key,
                    PF_RISK_ALERTS.c.alert_date == alert_date,
                )
            )
            .mappings()
            .one_or_none()
        )
        if existing is None:
            session.execute(
                insert(PF_RISK_ALERTS).values(
                    id=uuid.uuid4(),
                    portfolio_id=portfolio_id,
                    alert_type=alert.alert_type,
                    target_key=target_key,
                    alert_date=alert_date,
                    severity=alert.severity,
                    message=alert.message,
                    details=alert.details,
                    created_at=now,
                    updated_at=now,
                )
            )
            upserted += 1
        else:
            ack_reset = (
                existing["acknowledged_at"] is not None
                and existing["severity"] == "warning"
                and alert.severity == "critical"
            )
            values = {
                "severity": alert.severity,
                "message": alert.message,
                "details": alert.details,
                "updated_at": now,
            }
            if ack_reset:
                values["acknowledged_at"] = None
                values["acknowledged_by"] = None
            session.execute(
                update(PF_RISK_ALERTS).where(PF_RISK_ALERTS.c.id == existing["id"]).values(**values)
            )
            deduped += 1
    return upserted, deduped


def _row_to_alert_record(row) -> RiskAlertRecord:
    return RiskAlertRecord(
        id=str(row["id"]),
        portfolio_id=str(row["portfolio_id"]),
        alert_type=row["alert_type"],
        target_key=row["target_key"],
        alert_date=row["alert_date"].isoformat(),
        severity=row["severity"],
        message=row["message"],
        details=row["details"],
        created_at=row["created_at"].isoformat(),
        updated_at=row["updated_at"].isoformat(),
        acknowledged_at=row["acknowledged_at"].isoformat() if row["acknowledged_at"] else None,
        acknowledged_by=row["acknowledged_by"],
    )


def list_alert_history(
    session: Session,
    portfolio_id: uuid.UUID,
    alert_type: str | None = None,
    severity: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    unacked_only: bool = False,
    limit: int = 50,
) -> list[RiskAlertRecord]:
    stmt = select(PF_RISK_ALERTS).where(PF_RISK_ALERTS.c.portfolio_id == portfolio_id)
    if alert_type is not None:
        stmt = stmt.where(PF_RISK_ALERTS.c.alert_type == alert_type)
    if severity is not None:
        stmt = stmt.where(PF_RISK_ALERTS.c.severity == severity)
    if date_from is not None:
        stmt = stmt.where(PF_RISK_ALERTS.c.alert_date >= date_from)
    if date_to is not None:
        stmt = stmt.where(PF_RISK_ALERTS.c.alert_date <= date_to)
    if unacked_only:
        stmt = stmt.where(PF_RISK_ALERTS.c.acknowledged_at.is_(None))
    stmt = stmt.order_by(PF_RISK_ALERTS.c.alert_date.desc()).limit(limit)
    return [_row_to_alert_record(row) for row in session.execute(stmt).mappings().all()]


def acknowledge_alert(
    session: Session, alert_id: uuid.UUID, acknowledged_by: str
) -> RiskAlertRecord | None:
    now = datetime.now(UTC)
    result = session.execute(
        update(PF_RISK_ALERTS)
        .where(PF_RISK_ALERTS.c.id == alert_id)
        .values(acknowledged_at=now, acknowledged_by=acknowledged_by, updated_at=now)
    )
    if result.rowcount == 0:
        return None
    row = (
        session.execute(select(PF_RISK_ALERTS).where(PF_RISK_ALERTS.c.id == alert_id))
        .mappings()
        .one()
    )
    return _row_to_alert_record(row)


# ---------------------------------------------------------------------------
# P2 roadmap Task 3 — price-alert rules (new functionality; not part of the
# maverick verbatim port above).
# ---------------------------------------------------------------------------

PRICE_ALERT_CONDITION_TYPES = frozenset(
    {
        "price_above",
        "price_below",
        "change_pct_above",
        "change_pct_below",
        "volume_spike",
    }
)

PF_PRICE_ALERT_RULES = Table(
    "pf_price_alert_rules",
    METADATA,
    Column("id", Uuid, primary_key=True, default=uuid.uuid4),
    Column("symbol", String(10), nullable=False, index=True),
    Column("condition_type", String(20), nullable=False),
    Column("threshold", Numeric(18, 4), nullable=False),
    Column("enabled", Boolean, nullable=False, default=True),
    Column("note", String(200), nullable=True),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("updated_at", DateTime(timezone=True), nullable=False),
)


def _validate_rule_fields(
    symbol: str, condition_type: str, threshold: object
) -> tuple[str, str, Decimal]:
    if not isinstance(symbol, str) or re.fullmatch(r"\d{4}", symbol.strip()) is None:
        raise ValueError(f"Invalid symbol {symbol!r}: must be exactly 4 digits")
    if condition_type not in PRICE_ALERT_CONDITION_TYPES:
        raise ValueError(
            f"Invalid condition_type {condition_type!r}: "
            f"must be one of {sorted(PRICE_ALERT_CONDITION_TYPES)}"
        )
    try:
        value = Decimal(str(threshold))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError(f"Invalid threshold {threshold!r}: must be a number") from exc
    if condition_type in {"price_above", "price_below"} and value <= 0:
        raise ValueError(
            f"Invalid threshold {value} for {condition_type}: price thresholds must be positive"
        )
    if condition_type == "volume_spike" and value < 1:
        raise ValueError(
            f"Invalid threshold {value} for volume_spike: must be >= 1 (a multiple of average volume)"
        )
    return symbol.strip(), condition_type, value


def add_price_alert_rule(
    session: Session,
    symbol: str,
    condition_type: str,
    threshold: object,
    note: str | None = None,
) -> dict:
    """Insert one rule row and return it as a plain dict. Raises ValueError on
    invalid input (symbol must be 4 digits; condition_type a closed enum;
    threshold validated per condition type)."""
    symbol, condition_type, value = _validate_rule_fields(symbol, condition_type, threshold)
    now = datetime.now(UTC)
    rule_id = uuid.uuid4()
    session.execute(
        insert(PF_PRICE_ALERT_RULES).values(
            id=rule_id,
            symbol=symbol,
            condition_type=condition_type,
            threshold=value,
            enabled=True,
            note=note,
            created_at=now,
            updated_at=now,
        )
    )
    return {
        "id": str(rule_id),
        "symbol": symbol,
        "condition_type": condition_type,
        "threshold": value,
        "enabled": True,
        "note": note,
        "created_at": now.isoformat(),
        "updated_at": now.isoformat(),
    }


def remove_price_alert_rule(session: Session, rule_id: str | uuid.UUID) -> bool:
    """Delete one rule by id. Returns False when the id does not exist."""
    try:
        key = rule_id if isinstance(rule_id, uuid.UUID) else uuid.UUID(str(rule_id))
    except ValueError:
        return False
    result = session.execute(delete(PF_PRICE_ALERT_RULES).where(PF_PRICE_ALERT_RULES.c.id == key))
    return result.rowcount > 0


def list_price_alert_rules(session: Session, enabled_only: bool = False) -> list[dict]:
    stmt = select(PF_PRICE_ALERT_RULES)
    if enabled_only:
        stmt = stmt.where(PF_PRICE_ALERT_RULES.c.enabled.is_(True))
    stmt = stmt.order_by(PF_PRICE_ALERT_RULES.c.created_at)
    return [
        {
            "id": str(row["id"]),
            "symbol": row["symbol"],
            "condition_type": row["condition_type"],
            "threshold": row["threshold"],
            "enabled": bool(row["enabled"]),
            "note": row["note"],
            "created_at": row["created_at"].isoformat(),
            "updated_at": row["updated_at"].isoformat(),
        }
        for row in session.execute(stmt).mappings().all()
    ]
