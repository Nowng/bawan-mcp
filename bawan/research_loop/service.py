"""LedgerService -- the experiment-ledger domain service (RD-Agent B1 port).

CRUD over the two ledger tables plus the signature-dedup contract (design
§B1): ``signature = sha256("hypothesis|strategy|symbol|start|end|" +
json.dumps(parameters, sort_keys=True))`` -- the sorted-keys JSON dump makes
the signature insensitive to parameter key order. A create whose signature
collides returns ``{"duplicate": True, "existing_id": ...}`` and inserts
nothing.

Schema creation rides `platform.db.ensure_schema`'s memoized path (journal
precedent). Row payloads are plain dicts with ISO-8601 timestamp strings so
tool results are JSON-friendly without a pydantic layer.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from bawan.platform.db import ensure_schema

from . import db

#: experiment status lifecycle (design §B1)
STATUSES = ("proposed", "running", "completed", "abandoned")

#: finding kinds (design §B1)
FINDING_KINDS = ("hypothesis_test", "metric_observation",
                 "factor_evaluation", "other")


def experiment_signature(hypothesis: str, strategy: str, symbol: str,
                         start_date: str, end_date: str,
                         parameters: dict | None) -> str:
    """Deterministic dedup signature for an experiment registration."""
    payload = "|".join((hypothesis, strategy, symbol, start_date, end_date))
    payload += "|" + json.dumps(parameters or {}, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _row_to_experiment(row: Any) -> dict[str, Any]:
    data = dict(row._mapping)
    data["created_at"] = data["created_at"].isoformat()
    data["updated_at"] = data["updated_at"].isoformat()
    return data


def _row_to_finding(row: Any) -> dict[str, Any]:
    data = dict(row._mapping)
    data["created_at"] = data["created_at"].isoformat()
    return data


class LedgerService:
    """Experiment ledger: create/list/update/record_finding/get_summary."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    async def _ensure_schema(self) -> None:
        await asyncio.to_thread(ensure_schema, self._engine, db.METADATA)

    async def create(
        self,
        hypothesis: str,
        strategy: str,
        symbol: str,
        start_date: str = "",
        end_date: str = "",
        parameters: dict | None = None,
    ) -> dict[str, Any]:
        """Register an experiment; a signature collision reports the existing
        row instead of inserting (``{"duplicate": True, "existing_id": ...}``)."""
        await self._ensure_schema()
        signature = experiment_signature(
            hypothesis, strategy, symbol, start_date, end_date, parameters,
        )
        with Session(self._engine) as session:
            existing = session.execute(
                select(db.RESEARCH_EXPERIMENTS.c.id).where(
                    db.RESEARCH_EXPERIMENTS.c.signature == signature
                )
            ).scalar_one_or_none()
            if existing is not None:
                return {"duplicate": True, "existing_id": existing}
            inserted_id = insert_research_experiment(
                session,
                signature=signature,
                hypothesis=hypothesis,
                strategy=strategy,
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                parameters=parameters or {},
            )
            session.commit()
            return {"duplicate": False, "id": inserted_id}

    async def list(
        self, status: str = "", symbol: str = "", limit: int = 20
    ) -> list[dict[str, Any]]:
        """Experiments newest-first by id, optionally filtered by status/symbol."""
        await self._ensure_schema()
        with Session(self._engine) as session:
            stmt = select(db.RESEARCH_EXPERIMENTS)
            if status:
                stmt = stmt.where(db.RESEARCH_EXPERIMENTS.c.status == status)
            if symbol:
                stmt = stmt.where(db.RESEARCH_EXPERIMENTS.c.symbol == symbol)
            stmt = stmt.order_by(db.RESEARCH_EXPERIMENTS.c.id).limit(limit)
            return [_row_to_experiment(row) for row in session.execute(stmt)]

    async def update(
        self, experiment_id: int, status: str, notes: str = ""
    ) -> dict[str, Any] | None:
        """Set status (and notes when given); None when the experiment is gone."""
        await self._ensure_schema()
        with Session(self._engine) as session:
            row = session.execute(
                select(db.RESEARCH_EXPERIMENTS).where(
                    db.RESEARCH_EXPERIMENTS.c.id == experiment_id
                )
            ).one_or_none()
            if row is None:
                return None
            values: dict[str, Any] = {"status": status}
            if notes:
                values["notes"] = notes
            update_research_experiment(session, experiment_id, values)
            session.commit()
            refreshed = session.execute(
                select(db.RESEARCH_EXPERIMENTS).where(
                    db.RESEARCH_EXPERIMENTS.c.id == experiment_id
                )
            ).one()
            return _row_to_experiment(refreshed)

    async def record_finding(
        self, experiment_id: int, kind: str, content: str,
        metrics: dict | None = None,
    ) -> dict[str, Any] | None:
        """Attach a finding to an experiment; None when the experiment is gone
        (the application-level link -- there is no FK)."""
        await self._ensure_schema()
        with Session(self._engine) as session:
            exists = session.execute(
                select(db.RESEARCH_EXPERIMENTS.c.id).where(
                    db.RESEARCH_EXPERIMENTS.c.id == experiment_id
                )
            ).scalar_one_or_none()
            if exists is None:
                return None
            result = session.execute(
                db.RESEARCH_FINDINGS.insert().values(
                    experiment_id=experiment_id,
                    kind=kind,
                    content=content,
                    metrics=metrics,
                )
            )
            session.commit()
            row = session.execute(
                select(db.RESEARCH_FINDINGS).where(
                    db.RESEARCH_FINDINGS.c.id == result.inserted_primary_key[0]
                )
            ).one()
            return _row_to_finding(row)

    async def get_summary(self) -> dict[str, Any]:
        """Totals for the research-loop playbook: experiment count, the
        per-status breakdown (only statuses with rows appear), and the
        finding count."""
        await self._ensure_schema()
        with Session(self._engine) as session:
            experiments = len(
                session.execute(select(db.RESEARCH_EXPERIMENTS.c.id)).all()
            )
            by_status = {
                status: count
                for status in STATUSES
                if (count := len(
                    session.execute(
                        select(db.RESEARCH_EXPERIMENTS.c.id).where(
                            db.RESEARCH_EXPERIMENTS.c.status == status
                        )
                    ).all()
                )) > 0
            }
            findings = len(
                session.execute(select(db.RESEARCH_FINDINGS.c.id)).all()
            )
        return {
            "experiments": experiments,
            "by_status": by_status,
            "findings": findings,
        }


def insert_research_experiment(session: Session, **values: Any) -> int:
    result = session.execute(db.RESEARCH_EXPERIMENTS.insert().values(**values))
    return result.inserted_primary_key[0]


def update_research_experiment(
    session: Session, experiment_id: int, values: dict[str, Any]
) -> None:
    session.execute(
        update(db.RESEARCH_EXPERIMENTS)
        .where(db.RESEARCH_EXPERIMENTS.c.id == experiment_id)
        .values(**values)
    )
