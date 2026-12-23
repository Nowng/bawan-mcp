"""Research-experiment ledger storage (RD-Agent B1 port).

Table shapes follow `bawan/portfolio/journal.py`'s precedent: SQLAlchemy Core
`Table` + `MetaData`, Python-side `_now` defaults (no `server_default`), JSON
columns for structured payloads. Two tables, per design §B1:

- `research_experiments` -- one row per registered experiment; `signature`
  (sha256 hex, String(64), unique index) carries the dedup contract.
- `research_findings` -- observations attached to an experiment. The
  `experiment_id` link is application-level only, **no FK** (design §8④:
  findings survive experiment pruning; SQLite FK enforcement is off by
  default anyway, so a declared FK would be decorative).

`METADATA` rides the platform's memoized `ensure_schema` path (journal
precedent: `JournalService._ensure_schema`), so table creation happens on
first service use with no import-time DDL.
"""
from datetime import UTC, datetime

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Integer,
    MetaData,
    String,
    Table,
    Text,
)

METADATA = MetaData()


def _now() -> datetime:
    return datetime.now(UTC)


RESEARCH_EXPERIMENTS = Table(
    "research_experiments",
    METADATA,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("signature", String(64), nullable=False, unique=True),
    Column("hypothesis", Text, nullable=False),
    Column("strategy", String(100), nullable=False),
    Column("symbol", String(20), nullable=False, index=True),
    Column("start_date", String(10), nullable=False, default=""),
    Column("end_date", String(10), nullable=False, default=""),
    Column("parameters", JSON, nullable=False, default=dict),
    Column("status", String(20), nullable=False, default="proposed"),
    Column("notes", Text, nullable=True),
    Column("created_at", DateTime(timezone=True), nullable=False, default=_now),
    Column("updated_at", DateTime(timezone=True), nullable=False,
           default=_now, onupdate=_now),
)

RESEARCH_FINDINGS = Table(
    "research_findings",
    METADATA,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("experiment_id", Integer, nullable=False, index=True),
    Column("kind", String(30), nullable=False),
    Column("content", Text, nullable=False),
    Column("metrics", JSON, nullable=True),
    Column("created_at", DateTime(timezone=True), nullable=False, default=_now),
)
