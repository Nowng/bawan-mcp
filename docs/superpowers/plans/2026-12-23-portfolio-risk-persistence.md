# Portfolio Risk Persistence Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 把 risk 引擎的輸出持久化到 SQLite,新增 snapshot 趨勢查詢、每日告警去重、ack 工作流三個 MCP 工具。

**Architecture:** data.py 加兩張表(pf_risk_snapshots append-only、pf_risk_alerts 每日 upsert+ack)+五個 helper(_extract_target_key + 四個 CRUD);service.py 加三個 orchestration 方法(save_risk_snapshot / get_alert_history / acknowledge_risk_alert,沿用 read/write session 模式);新檔 tools_risk.py 放三個工具函數(自有 configure/register,跟 tools_journal.py 模式);types.py 加三個 Pydantic model。service_risk.py 不改動(純計算函數已足夠)。

**Tech Stack:** Python ≥3.12、SQLAlchemy Core(Table/Metadata,非 ORM)、Pydantic v2、pytest、FastMCP ToolRegistrar、import-linter layers 契約。

**Spec:** `docs/superpowers/specs/2026-12-23-portfolio-risk-persistence-design.md`(commit 01e7c66,已核准)

**環境注意:** 一律用 `.venv/bin/ruff`(0.17.1);測試指令前綴 `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest`。portfolio 測試目錄是 `tests/portfolio/`(設計文件誤寫 tests/unit/,以實際慣例為準)。

---

## File Structure

| 檔案 | 動作 | 職責 |
|---|---|---|
| `bawan/portfolio/types.py` | 修改 | +RiskSnapshotSaved、+RiskAlertRecord、+AlertHistoryResult |
| `bawan/portfolio/data.py` | 修改 | +PF_RISK_SNAPSHOTS、+PF_RISK_ALERTS 表;+_extract_target_key、+insert_risk_snapshot、+upsert_risk_alerts、+list_alert_history、+acknowledge_alert |
| `bawan/portfolio/service.py` | 修改 | +save_risk_snapshot、+get_alert_history、+acknowledge_risk_alert(PortfolioService 方法) |
| `bawan/portfolio/tools_risk.py` | 新增 | 三個工具函數 + configure/register |
| `bawan/portfolio/tools.py` | 修改 | register() 尾端呼叫 tools_risk.register(registrar)(避免 505 行檔再膨脹,函數本体在 tools_risk.py) |
| `bawan/portfolio/__init__.py` | 修改 | wiring:import tools_risk + configure(portfolio) |
| `pyproject.toml` | 修改 | importlinter tools 層 colon 列加 tools_risk |
| `tests/portfolio/test_data.py` | 修改 | 新表 CRUD/upsert/ack 重置測試 |
| `tests/portfolio/test_service.py` | 修改 | service 三方法測試(StubMarketData) |
| `tests/portfolio/test_tools.py` | 修改 | _EXPECTED_TOOL_NAMES 22→25、StubService +3、annotation 測試 |

**執行順序:** Task 1(types)→ Task 2(data 表)→ Task 3(data CRUD helper)→ Task 4(_extract_target_key)→ Task 5(service)→ Task 6(tools_risk + wiring + layers 契約)→ Task 7(全量 regression)。每個 Task 內 TDD:先寫失敗測試→實作→過→commit。

---

### Task 1: types.py 三個新 Pydantic model

**Files:**
- Modify: `bawan/portfolio/types.py`(RiskAlertsResult 類別之後,約 :175 附近插入)
- Test: `tests/portfolio/test_types.py`

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_types.py` 加:

```python
def test_risk_snapshot_saved_defaults():
    from bawan.portfolio.types import RiskSnapshotSaved
    snap = RiskSnapshotSaved(
        snapshot_id="uuid-1",
        captured_at="2026-12-23T15:00:00+00:00",
        total_value=1000.0,
        max_sector_pct=0.35,
        portfolio_var_95=12.5,
        portfolio_var_99=20.0,
        total_pnl=50.0,
        position_count=3,
        alerts_upserted=2,
        alerts_deduped=1,
    )
    assert snap.snapshot_id == "uuid-1"
    assert snap.alerts_deduped == 1


def test_risk_alert_record_optional_ack():
    from bawan.portfolio.types import RiskAlertRecord
    rec = RiskAlertRecord(
        id="uuid-2",
        portfolio_id="uuid-1",
        alert_type="concentration",
        target_key="Technology",
        alert_date="2026-12-23",
        severity="warning",
        message="Sector 'Technology' represents 35.0% ...",
        details={"sector": "Technology", "pct": 0.35},
        created_at="2026-12-23T15:00:00+00:00",
        updated_at="2026-12-23T15:00:00+00:00",
    )
    assert rec.acknowledged_at is None
    assert rec.acknowledged_by is None


def test_alert_history_result_carries_list():
    from bawan.portfolio.types import AlertHistoryResult
    result = AlertHistoryResult(alert_count=0, alerts=[])
    assert result.alert_count == 0
    assert result.alerts == []
```

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_types.py -q`
Expected: 3 個 ImportError/AttributeError 失敗(RiskSnapshotSaved 不存在)。

- [ ] **Step 3: 實作**

在 `bawan/portfolio/types.py` RiskAlertsResult 之後加三個 class(注意檔案 docstring 有「verbatim port」註記,新增加需附註「bawan addition: risk persistence models, not in upstream maverick」):

```python
class RiskSnapshotSaved(BaseModel):
    """Result of persisting one risk snapshot (bawan addition)."""

    snapshot_id: str
    captured_at: str
    total_value: float
    max_sector_pct: float
    portfolio_var_95: float
    portfolio_var_99: float
    total_pnl: float
    position_count: int
    alerts_upserted: int
    alerts_deduped: int


class RiskAlertRecord(BaseModel):
    """One persisted pf_risk_alerts row (bawan addition)."""

    id: str
    portfolio_id: str
    alert_type: str
    target_key: str
    alert_date: str
    severity: str
    message: str
    details: dict[str, Any]
    created_at: str
    updated_at: str
    acknowledged_at: str | None = None
    acknowledged_by: str | None = None


class AlertHistoryResult(BaseModel):
    """Carrier for alert history queries (bawan addition)."""

    alert_count: int
    alerts: list[RiskAlertRecord]
```

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_types.py -q`
Expected: PASS。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/types.py tests/portfolio/test_types.py
git commit -m "feat(portfolio): add risk persistence pydantic models"
```

---

### Task 2: data.py 兩張新表

**Files:**
- Modify: `bawan/portfolio/data.py`(import 區 + PF_POSITIONS 之後)
- Test: `tests/portfolio/test_data.py`

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_data.py` 加:

```python
from bawan.portfolio.data import PF_RISK_ALERTS, PF_RISK_SNAPSHOTS
from sqlalchemy import inspect


def test_risk_tables_registered(factory):
    inspector = inspect(factory.kw["bind"])
    tables = set(inspector.get_table_names())
    assert "pf_risk_snapshots" in tables
    assert "pf_risk_alerts" in tables


def test_pf_risk_alerts_unique_constraint(factory):
    inspector = inspect(factory.kw["bind"])
    uniques = {
        tuple(col["column_name"] for col in u["columns"])
        for u in inspector.get_unique_constraints("pf_risk_alerts")
    }
    assert ("portfolio_id", "alert_type", "target_key", "alert_date") in uniques


def test_pf_risk_snapshots_columns(factory):
    inspector = inspect(factory.kw["bind"])
    cols = {c["name"] for c in inspector.get_columns("pf_risk_snapshots")}
    expected = {
        "id", "portfolio_id", "captured_at", "total_value", "max_sector_pct",
        "portfolio_var_95", "portfolio_var_99", "total_pnl", "position_count",
        "sector_concentration",
    }
    assert expected == cols
```

注意:factory fixture 回傳 sessionmaker,`factory.kw["bind"]` 拿 engine;若現有 fixture 未暴露此型別,改用測試內自建 engine(参考 test_data.py 頂部現有 pattern)。

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k risk`
Expected: ImportError(PF_RISK_SNAPSHOTS 不存在)。

- [ ] **Step 3: 實作表定義**

`bawan/portfolio/data.py`:

1. import 區(:37-53)加 `Date`, `Integer`, `JSON` 到 sqlalchemy import 列。
2. PF_POSITIONS 之後加:

```python
PF_RISK_SNAPSHOTS = Table(
    "pf_risk_snapshots",
    METADATA,
    Column("id", Uuid, primary_key=True, default=uuid.uuid4),
    Column("portfolio_id", Uuid, ForeignKey("pf_portfolios.id", ondelete="CASCADE"), nullable=False, index=True),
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
    Column("portfolio_id", Uuid, ForeignKey("pf_portfolios.id", ondelete="CASCADE"), nullable=False, index=True),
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
        "portfolio_id", "alert_type", "target_key", "alert_date",
        name="uq_pf_risk_alerts_daily",
    ),
)
```

注意:確認 data.py 既有 import 已有 `uuid` 模組(PF_PORTFOLIOS default=uuid.uuid4 在用);若無,加 `import uuid`。`Date`/`Integer`/`JSON` 從 sqlalchemy import。

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k risk`
Expected: PASS。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/data.py tests/portfolio/test_data.py
git commit -m "feat(portfolio): add pf_risk_snapshots and pf_risk_alerts tables"
```

---
### Task 3: data.py 四個 CRUD helper

**Files:**
- Modify: `bawan/portfolio/data.py`(檔尾)
- Test: `tests/portfolio/test_data.py`

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_data.py` 加(用既有 factory fixture;RiskDashboard/RiskAlert 從 bawan.portfolio.types import):

```python
from datetime import date, datetime, timezone

from bawan.portfolio.types import RiskAlert, RiskDashboard


def _snapshot(**overrides):
    base = dict(
        total_value=10000.0,
        sector_concentration={"Technology": 0.5, "Finance": 0.5},
        max_sector_pct=0.5,
        portfolio_var_95=100.0,
        portfolio_var_99=180.0,
        total_pnl=250.0,
        position_count=2,
    )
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
    from bawan.portfolio.data import PF_RISK_SNAPSHOTS
    from sqlalchemy import select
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
    from bawan.portfolio.data import PF_RISK_ALERTS, upsert_risk_alerts
    from sqlalchemy import select
    with factory() as session:
        pid = _create_portfolio(session)
        day = date(2026, 12, 23)
        upserted, deduped = upsert_risk_alerts(session, pid, [_alert(severity="warning")], day)
        session.commit()
        assert upserted == 1 and deduped == 0
        # 同日同 key 再 upsert → 更新不新增
        upserted2, deduped2 = upsert_risk_alerts(
            session, pid, [_alert(severity="critical")], day
        )
        session.commit()
        assert upserted2 == 0 and deduped2 == 1
        rows = session.execute(select(PF_RISK_ALERTS)).mappings().all()
        assert len(rows) == 1
        assert rows[0]["severity"] == "critical"


def test_upsert_risk_alerts_ack_reset_only_on_escalation(factory):
    from bawan.portfolio.data import PF_RISK_ALERTS, upsert_risk_alerts
    from sqlalchemy import select
    with factory() as session:
        pid = _create_portfolio(session)
        day = date(2026, 12, 23)
        upsert_risk_alerts(session, pid, [_alert(severity="warning")], day)
        # 手動 ack
        from bawan.portfolio.data import acknowledge_alert
        row_id = session.execute(select(PF_RISK_ALERTS.id)).scalar_one()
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
        upsert_risk_alerts(session, pid, [_alert(alert_type="drawdown", target="AAPL", ticker="AAPL")], date(2026, 12, 22))
        session.commit()
        all_rows = list_alert_history(session, portfolio_id=pid)
        assert len(all_rows) == 2
        only_23 = list_alert_history(session, portfolio_id=pid, date_from=date(2026, 12, 23))
        assert len(only_23) == 1
        only_conc = list_alert_history(session, portfolio_id=pid, alert_type="concentration")
        assert len(only_conc) == 1


def test_acknowledge_alert_sets_fields(factory):
    from bawan.portfolio.data import acknowledge_alert, upsert_risk_alerts, PF_RISK_ALERTS
    from sqlalchemy import select
    with factory() as session:
        pid = _create_portfolio(session)
        upsert_risk_alerts(session, pid, [_alert()], date(2026, 12, 23))
        row_id = session.execute(select(PF_RISK_ALERTS.id)).scalar_one()
        rec = acknowledge_alert(session, row_id, "reviewer")
        session.commit()
        assert rec is not None
        assert rec.acknowledged_by == "reviewer"
        assert rec.acknowledged_at is not None
        # 不存在的 id → None
        import uuid as _uuid
        assert acknowledge_alert(session, _uuid.uuid4(), "x") is None
```

注意:`_create_portfolio(session)` 是測試內小 helper(若 test_data.py 已有建 portfolio 的 helper 就沿用;沒有的話加一個:`def _create_portfolio(session): from bawan.portfolio.data import get_or_create_portfolio; return get_or_create_portfolio(session, "default", "test")`)。

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k "snapshot or alert"`
Expected: ImportError(函數不存在)。

- [ ] **Step 3: 實作 helper**

在 `bawan/portfolio/data.py` 檔尾加。需要 import:`from datetime import UTC, date, datetime, timedelta`、`from bawan.portfolio.types import RiskAlert, RiskAlertRecord, RiskDashboard`、`case, func` 從 sqlalchemy(ack 重置用 CASE)。

```python
def insert_risk_snapshot(session: Session, portfolio_id: uuid.UUID, snapshot: RiskDashboard) -> uuid.UUID:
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
        existing = session.execute(
            select(PF_RISK_ALERTS).where(
                PF_RISK_ALERTS.c.portfolio_id == portfolio_id,
                PF_RISK_ALERTS.c.alert_type == alert.alert_type,
                PF_RISK_ALERTS.c.target_key == target_key,
                PF_RISK_ALERTS.c.alert_date == alert_date,
            )
        ).mappings().one_or_none()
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
            values = dict(
                severity=alert.severity,
                message=alert.message,
                details=alert.details,
                updated_at=now,
            )
            if ack_reset:
                values["acknowledged_at"] = None
                values["acknowledged_by"] = None
            session.execute(
                update(PF_RISK_ALERTS)
                .where(PF_RISK_ALERTS.c.id == existing["id"])
                .values(**values)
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


def acknowledge_alert(session: Session, alert_id: uuid.UUID, acknowledged_by: str) -> RiskAlertRecord | None:
    now = datetime.now(UTC)
    result = session.execute(
        update(PF_RISK_ALERTS)
        .where(PF_RISK_ALERTS.c.id == alert_id)
        .values(acknowledged_at=now, acknowledged_by=acknowledged_by, updated_at=now)
    )
    if result.rowcount == 0:
        return None
    row = session.execute(
        select(PF_RISK_ALERTS).where(PF_RISK_ALERTS.c.id == alert_id)
    ).mappings().one()
    return _row_to_alert_record(row)
```

注意:`Session` type 已在 data.py import(:57)。`update`/`select`/`insert` 已 import(:37-53)。datetime/date/UTC import 需確認(data.py 頂部若無 `from datetime import ...` 則加)。ack 重置在 Python 端判斷 escalation 條件后用一般 update+values(不需要 SQL CASE)。

`_extract_target_key` 的定義與測試見 Task 4(放 data.py 模組級私有函數,避免 data→service 反向 import 違反 layers 契約)。

---

### Task 4: data.py `_extract_target_key` helper

**Files:**
- Modify: `bawan/portfolio/data.py`(helper 區,insert_risk_snapshot 之前)
- Test: `tests/portfolio/test_data.py`

**架構決定:** `_extract_target_key` 放 data.py 模組級私有函數(純字串邏輯)。data.py import service_risk 會違反 layers 契約(data 層 < service 層),所以不从 service_risk import。Task 3 的 upsert_risk_alerts 直接用這個同模組函數。

- [ ] **Step 1: 寫失敗測試**

```python
def test_extract_target_key_fallback_chain():
    from bawan.portfolio.data import _extract_target_key
    assert _extract_target_key({"ticker": "2330"}) == "2330"
    assert _extract_target_key({"sector": "Technology"}) == "Technology"
    assert _extract_target_key({"loss_pct": 0.2}) == "portfolio"
    assert _extract_target_key({}) == "portfolio"
```

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k extract_target`
Expected: ImportError。

- [ ] **Step 3: 實作**

在 `bawan/portfolio/data.py` 加(放在 insert_risk_snapshot 之前):

```python
def _extract_target_key(details: dict) -> str:
    """Derive a dedup target key from alert details; fall back to 'portfolio'."""
    for key in ("ticker", "sector", "position_id"):
        value = details.get(key)
        if value:
            return str(value)
    return "portfolio"
```

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q`
Expected: 全 PASS。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/data.py tests/portfolio/test_data.py
git commit -m "feat(portfolio): add _extract_target_key for alert dedup"
```

---

### Task 5: service.py 三個 orchestration 方法

**Files:**
- Modify: `bawan/portfolio/service.py`(get_risk_alerts 之後,檔尾)
- Test: `tests/portfolio/test_service.py`

**模式**:沿用 add_position 的 read/write session 模式。save_risk_snapshot = pre-read(positions+prices)→ compute dashboard+alerts → write transaction(lock_portfolio + insert snapshot + upsert alerts)。list/ack 用 read_only_session_scope / session_scope。

**命名決定(避免方法名与 data 函數同名衝突遞迴)**:service 方法取名 `save_risk_snapshot` / `get_alert_history` / `acknowledge_risk_alert`;data 函數保持 `insert_risk_snapshot` / `upsert_risk_alerts` / `list_alert_history` / `acknowledge_alert`。

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_service.py` 加(参考既有 fixture 模式:DatabaseSettings(url=sqlite tmp)→create_engine_from_settings→ensure_schema(engine,METADATA)→PortfolioService(engine, StubMarketData(...))):

```python
import asyncio
from decimal import Decimal


async def test_save_risk_snapshot_persists_row(tmp_path):
    from bawan.platform.config import DatabaseSettings
    from bawan.platform.db import create_engine_from_settings, ensure_schema
    from bawan.portfolio.data import METADATA, PF_RISK_SNAPSHOTS
    from bawan.portfolio.service import PortfolioService
    from sqlalchemy import select

    settings = DatabaseSettings(url=f"sqlite:///{tmp_path}/risk.db", use_pooling=True)
    engine = create_engine_from_settings(settings)
    ensure_schema(engine, METADATA)
    service = PortfolioService(engine, StubMarketData(quotes={"AAPL": 150.0}))

    await service.add_position(
        user_id="default", portfolio_name="default", ticker="AAPL",
        shares=Decimal("10"), average_cost_basis=Decimal("100"),
    )
    result = await service.save_risk_snapshot(user_id="default", portfolio_name="default")
    assert result.position_count == 1
    assert result.snapshot_id
    with service._session_factory() as session:
        rows = session.execute(select(PF_RISK_SNAPSHOTS)).mappings().all()
    assert len(rows) == 1


async def test_save_risk_snapshot_appends_but_alerts_dedupe(tmp_path):
    """同日兩筆 snapshot 各自 append(append-only);同 alert 同日去重。"""
    # 建 service + position(同上),save 兩次
    # assert: PF_RISK_SNAPSHOTS 2 列;PF_RISK_ALERTS 同 (type,target,date) 仅 1 列,
    #         第二筆 alerts_deduped >= 第一筆 alerts_upserted 中重复者


async def test_get_alert_history_via_service(tmp_path):
    # save 一次产生 alert 后:
    # result = await service.get_alert_history("default", "default")
    # assert isinstance(result, AlertHistoryResult); result.alert_count == len(result.alerts)
    # 帶 filters: alert_type="concentration" / unacked_only=True / date_from / date_to / limit


async def test_acknowledge_risk_alert_via_service(tmp_path):
    # save 产生 alert 后:
    # history = await service.get_alert_history("default", "default")
    # rec = await service.acknowledge_risk_alert("default", "default", history.alerts[0].id, "reviewer")
    # assert rec.acknowledged_by == "reviewer" and rec.acknowledged_at
    # 再 get_alert_history(unacked_only=True) 看不到该 alert
    # 不存在的 id → None
```

(完整 body 由實作者依既有 test_service.py fixture 補全;上方为骨架与斷言方向。async 測試需確認 pytest asyncio mode — 跟隨檔內既有 async 測試的 marker/模式。)

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_service.py -q -k "risk_snapshot or alert_history or acknowledge_risk"`
Expected: AttributeError(save_risk_snapshot 不存在)。

- [ ] **Step 3: 實作**

`bawan/portfolio/service.py` import 區擴充:
- :40 data import 列加 `insert_risk_snapshot, upsert_risk_alerts, list_alert_history, acknowledge_alert, lock_portfolio, get_or_create_portfolio`(lock_portfolio/get_or_create_portfolio 若已 import 则沿用)
- types import 加 `RiskSnapshotSaved, RiskAlertRecord, AlertHistoryResult`

get_risk_alerts 方法之後加三個方法:

```python
    async def save_risk_snapshot(
        self, user_id: str, portfolio_name: str
    ) -> RiskSnapshotSaved:
        """Capture current risk state: append snapshot + upsert today's alerts."""
        await self._ensure_schema()
        positions = await self._read_positions(user_id, portfolio_name)
        prices = await self._fetch_quote_prices([p.ticker for p in positions])
        dashboard = service_risk.get_risk_dashboard(positions, prices, self._settings)
        alerts_result = service_risk.get_risk_alerts(positions, prices, self._settings)
        alert_date = date.today()

        def _write() -> RiskSnapshotSaved:
            with session_scope(self._session_factory, sqlite_immediate=True) as session:
                portfolio_id = lock_portfolio(session, user_id, portfolio_name)
                snapshot_id = insert_risk_snapshot(session, portfolio_id, dashboard)
                upserted, deduped = upsert_risk_alerts(
                    session, portfolio_id, alerts_result.alerts, alert_date
                )
            return RiskSnapshotSaved(
                snapshot_id=str(snapshot_id),
                captured_at=datetime.now(UTC).isoformat(),
                total_value=dashboard.total_value,
                max_sector_pct=dashboard.max_sector_pct,
                portfolio_var_95=dashboard.portfolio_var_95,
                portfolio_var_99=dashboard.portfolio_var_99,
                total_pnl=dashboard.total_pnl,
                position_count=dashboard.position_count,
                alerts_upserted=upserted,
                alerts_deduped=deduped,
            )

        return await asyncio.to_thread(_write)

    async def get_alert_history(
        self,
        user_id: str,
        portfolio_name: str,
        alert_type: str | None = None,
        severity: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        unacked_only: bool = False,
        limit: int = 50,
    ) -> AlertHistoryResult:
        """Query persisted risk alert history."""
        await self._ensure_schema()

        def _read() -> AlertHistoryResult:
            with read_only_session_scope(self._session_factory) as session:
                portfolio_id = get_or_create_portfolio(session, user_id, portfolio_name)
                records = list_alert_history(
                    session,
                    portfolio_id,
                    alert_type=alert_type,
                    severity=severity,
                    date_from=date_from,
                    date_to=date_to,
                    unacked_only=unacked_only,
                    limit=limit,
                )
            return AlertHistoryResult(alert_count=len(records), alerts=records)

        return await asyncio.to_thread(_read)

    async def acknowledge_risk_alert(
        self, user_id: str, portfolio_name: str, alert_id: str, acknowledged_by: str
    ) -> RiskAlertRecord | None:
        """Acknowledge one persisted alert row."""
        await self._ensure_schema()

        def _write() -> RiskAlertRecord | None:
            import uuid as _uuid

            with session_scope(self._session_factory, sqlite_immediate=True) as session:
                lock_portfolio(session, user_id, portfolio_name)
                return acknowledge_alert(session, _uuid.UUID(alert_id), acknowledged_by)

        return await asyncio.to_thread(_write)
```

注意:
- `acknowledge_risk_alert` 方法內呼叫 `acknowledge_alert(session, ...)` 是 data 函數(方法名不同,不遞迴)。
- `get_alert_history` 方法內呼叫 `list_alert_history(...)` 是 data 函數(方法名不同,不遞迴)。
- alert_id 非法 UUID 時 `_uuid.UUID()` 会 raise ValueError — 工具層负责 catching(見 Task 6)。
- datetime/date/UTC/asyncio import 確認服務檔頂部已有(:28-29)。

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_service.py -q`
Expected: 全 PASS。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/service.py tests/portfolio/test_service.py
git commit -m "feat(portfolio): add risk snapshot save, alert history, and ack service methods"
```

---

### Task 6: tools_risk.py 三個工具 + wiring + layers 契約

**Files:**
- Create: `bawan/portfolio/tools_risk.py`
- Modify: `bawan/portfolio/tools.py`(register() 尾端)、`bawan/portfolio/__init__.py`(wiring)、`pyproject.toml`(layers 契約)
- Test: `tests/portfolio/test_tools.py`

- [ ] **Step 1: 寫失敗測試**

在 `tests/portfolio/test_tools.py`:

1. `_EXPECTED_TOOL_NAMES`(:1236)加三名 → 25 個:
```python
    "portfolio_risk_snapshot_save",
    "portfolio_risk_alerts_list",
    "portfolio_risk_alert_acknowledge",
```
2. 測試名 `test_register_attaches_twenty_two_tools`(:1279)改名 `test_register_attaches_twenty_five_tools`(斷言不變,仍 == _EXPECTED_TOOL_NAMES)。
3. `_READ_ONLY_NAMES`(:~1265)加 `"portfolio_risk_alerts_list"`。
4. StubService(:354)加三個方法+記錄欄位:
```python
        # __init__ 加:
        self.risk_snapshot_save_calls = []
        self.alert_history_calls = []
        self.acknowledge_risk_alert_calls = []
        self.risk_snapshot_result = _risk_snapshot_saved()   # 模組層 helper,見下
        self.alert_history_result = _alert_history_result()
        self.acknowledge_risk_result = _risk_alert_record()

        # 方法:
        async def save_risk_snapshot(self, user_id, portfolio_name):
            self.risk_snapshot_save_calls.append((user_id, portfolio_name))
            return self.risk_snapshot_result

        async def get_alert_history(self, user_id, portfolio_name, **filters):
            self.alert_history_calls.append((user_id, portfolio_name, filters))
            return self.alert_history_result

        async def acknowledge_risk_alert(self, user_id, portfolio_name, alert_id, acknowledged_by):
            self.acknowledge_risk_alert_calls.append((user_id, portfolio_name, alert_id, acknowledged_by))
            return self.acknowledge_risk_result
```
5. 模組層 result helper(放 StubService 附近,用 Task 1 的 types):
```python
def _risk_snapshot_saved():
    from bawan.portfolio.types import RiskSnapshotSaved
    return RiskSnapshotSaved(
        snapshot_id="snap-1", captured_at="2026-12-23T15:00:00+00:00",
        total_value=1000.0, max_sector_pct=0.35, portfolio_var_95=12.5,
        portfolio_var_99=20.0, total_pnl=50.0, position_count=3,
        alerts_upserted=2, alerts_deduped=1,
    )


def _alert_history_result():
    from bawan.portfolio.types import AlertHistoryResult, RiskAlertRecord
    return AlertHistoryResult(
        alert_count=1,
        alerts=[RiskAlertRecord(
            id="alert-1", portfolio_id="pf-1", alert_type="concentration",
            target_key="Technology", alert_date="2026-12-23", severity="warning",
            message="msg", details={"sector": "Technology", "pct": 0.35},
            created_at="2026-12-23T15:00:00+00:00", updated_at="2026-12-23T15:00:00+00:00",
        )],
    )


def _risk_alert_record():
    from bawan.portfolio.types import RiskAlertRecord
    return RiskAlertRecord(
        id="alert-1", portfolio_id="pf-1", alert_type="concentration",
        target_key="Technology", alert_date="2026-12-23", severity="warning",
        message="msg", details={"sector": "Technology"},
        created_at="2026-12-23T15:00:00+00:00", updated_at="2026-12-23T15:00:00+00:00",
        acknowledged_at="2026-12-23T16:00:00+00:00", acknowledged_by="reviewer",
    )
```
6. 工具行為測試(跟隨檔內既有工具測試模式,_configure() + StubService):
```python
async def test_risk_snapshot_save_tool():
    service = StubService()
    _configure(service)
    result = await tools.portfolio_risk_snapshot_save(portfolio_name="default")
    assert result["status"] == "success"
    assert result["snapshot_id"] == "snap-1"
    assert service.risk_snapshot_save_calls == [("default", "default")]


async def test_risk_alerts_list_tool():
    service = StubService()
    _configure(service)
    result = await tools.portfolio_risk_alerts_list(unacked_only=True, limit=10)
    assert result["status"] == "success"
    assert result["alert_count"] == 1


async def test_risk_alert_acknowledge_tool():
    service = StubService()
    _configure(service)
    result = await tools.portfolio_risk_alert_acknowledge(alert_id="alert-1", acknowledged_by="rev")
    assert result["status"] == "success"
    assert result["acknowledged_by"] == "reviewer"


async def test_risk_alert_acknowledge_invalid_uuid():
    service = StubService()
    _configure(service)
    result = await tools.portfolio_risk_alert_acknowledge(alert_id="not-a-uuid", acknowledged_by="rev")
    assert result["status"] == "error"
```
注意:工具函數本體在 tools_risk.py,但測試透過 `tools.portfolio_risk_snapshot_save` 呼叫(因為 tools.py register 時引用 tools_risk 的函數;測試端從 tools import 或從 tools_risk import — 跟隨檔內既有 journal 工具測試的 import 模式決定。若既有 journal 測試是 `from bawan.portfolio import tools_journal` 直接測,則本測試也直接測 tools_risk。)

7. annotation 測試:
```python
async def test_risk_tools_annotations():
    mcp = FastMCP("test")
    tools.register(ToolRegistrar(mcp))
    save_tool = await mcp.get_tool(name="portfolio_risk_snapshot_save")
    assert save_tool.annotations.read_only_hint is False
    list_tool = await mcp.get_tool(name="portfolio_risk_alerts_list")
    assert list_tool.annotations.read_only_hint is True
    ack_tool = await mcp.get_tool(name="portfolio_risk_alert_acknowledge")
    assert ack_tool.annotations.read_only_hint is False
```

- [ ] **Step 2: 跑測試確認失敗**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_tools.py -q -k "risk_snapshot or risk_alerts or acknowledge or twenty_five"`
Expected: FAIL(工具未註冊/函數不存在)。

- [ ] **Step 3: 實作 tools_risk.py**

Create `bawan/portfolio/tools_risk.py`(跟隨 tools_journal.py 的自有 global 模式,避免 circular import):

```python
"""Risk-persistence MCP tool functions for the portfolio domain.

Split out of tools.py following the tools_journal.py pattern: owns a module
level _service reference set via configure() to avoid circular imports
(tools.py imports these functions at module level for registration).
"""

from __future__ import annotations

from typing import Any

from bawan.portfolio.service import PortfolioService

_service: PortfolioService | None = None


def configure(service: PortfolioService) -> None:
    global _service
    _service = service


def _require_service() -> PortfolioService:
    if _service is None:
        raise RuntimeError(
            "portfolio.tools_risk: configure(service) was not called"
        )
    return _service


async def portfolio_risk_snapshot_save(portfolio_name: str = "default") -> dict[str, Any]:
    """Capture the current risk state as a persistent snapshot and upsert today's alerts."""
    try:
        service = _require_service()
        result = await service.save_risk_snapshot("default", portfolio_name)
        return {"status": "success", **result.model_dump(mode="json")}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)}


async def portfolio_risk_alerts_list(
    unacked_only: bool = False,
    date_from: str | None = None,
    date_to: str | None = None,
    alert_type: str | None = None,
    severity: str | None = None,
    limit: int = 50,
    portfolio_name: str = "default",
) -> dict[str, Any]:
    """Query persisted risk alert history (newest first)."""
    try:
        service = _require_service()
        from datetime import date as _date

        result = await service.get_alert_history(
            "default",
            portfolio_name,
            alert_type=alert_type,
            severity=severity,
            date_from=_date.fromisoformat(date_from) if date_from else None,
            date_to=_date.fromisoformat(date_to) if date_to else None,
            unacked_only=unacked_only,
            limit=limit,
        )
        return {
            "status": "success",
            "alert_count": result.alert_count,
            "alerts": [r.model_dump(mode="json") for r in result.alerts],
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)}


async def portfolio_risk_alert_acknowledge(
    alert_id: str, acknowledged_by: str = "agent", portfolio_name: str = "default"
) -> dict[str, Any]:
    """Acknowledge one persisted risk alert row."""
    try:
        service = _require_service()
        record = await service.acknowledge_risk_alert(
            "default", portfolio_name, alert_id, acknowledged_by
        )
        if record is None:
            return {"status": "error", "error": f"alert {alert_id} not found"}
        return {"status": "success", **record.model_dump(mode="json")}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc)}
```

注意:date_from/date_to 解析失敗会 raise ValueError → 被 except 捕获回 error(與既有工具 error 模式一致)。invalid UUID 在 service 層 `_uuid.UUID()` raise → 同樣被捕获。

**wiring 三處:**

1. `bawan/portfolio/tools.py`:
   - 頂部 import 加 `from bawan.portfolio import tools_risk`(跟 :13 tools_journal 並列)
   - `register(registrar)` 尾端(resource 註冊之前或之後皆可)加:
```python
    tools_risk.register(register)
```
   并在 tools_risk.py 加 register:
```python
_READ_ANNOTATIONS = {"read_only_hint": True}
_WRITE_ANNOTATIONS = {"read_only_hint": False, "destructive_hint": False, "idempotent_hint": False}


def register(register) -> None:
    register.tool(name=portfolio_risk_snapshot_save.__name__, annotations=_WRITE_ANNOTATIONS)(portfolio_risk_snapshot_save)
    register.tool(name=portfolio_risk_alerts_list.__name__, annotations=_READ_ANNOTATIONS)(portfolio_risk_alerts_list)
    register.tool(name=portfolio_risk_alert_acknowledge.__name__, annotations=_WRITE_ANNOTATIONS)(portfolio_risk_alert_acknowledge)
```
   (register 參數名對齊既有 registrar 用法 — 检查 tools.py register() 内 registrar.tool 的實際簽名後对齐;若 registrar 是 ToolRegistrar 物件且有 .tool(name=..., annotations=...) 方法,直接用。)

2. `bawan/portfolio/__init__.py`(:55-73 wiring 區):
```python
    from bawan.portfolio import tools_risk as portfolio_tools_risk
    ...
    portfolio_tools.configure(portfolio, journal_service=journal)
    portfolio_tools_risk.configure(portfolio)
    portfolio_tools.register(registrar)
```
   (tools_risk.register 已由 tools.register 呼叫,所以 wiring 只需 configure。)

3. `pyproject.toml` "Bawan portfolio layers are forward-only" 契約 layers 第一列(依契約名稱定位,非行號;現為 :119):
```
"bawan.portfolio.tools : bawan.portfolio.tools_journal : bawan.portfolio.tools_risk"
```
   (colon = 同層互 import 允许;tools_risk 与 tools/tools_journal 同層。)

- [ ] **Step 4: 跑測試確認通過**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_tools.py -q`
Expected: 全 PASS(25 tools)。

- [ ] **Step 5: Commit**

```bash
git add bawan/portfolio/tools_risk.py bawan/portfolio/tools.py bawan/portfolio/__init__.py pyproject.toml tests/portfolio/test_tools.py
git commit -m "feat(portfolio): add risk persistence MCP tools (snapshot save, alert list, ack)"
```

---

### Task 7: 全量 regression + 契約驗證

**Files:** 無新改動(驗證 only;若有問題修到綠為止)

- [ ] **Step 1: ruff**

Run: `.venv/bin/ruff check bawan tests && .venv/bin/ruff format --check bawan/portfolio/data.py bawan/portfolio/service.py bawan/portfolio/tools_risk.py bawan/portfolio/types.py`
Expected: All checks passed / would reformat 為 0(若有 format drift 跑 `.venv/bin/ruff format` 修)。

- [ ] **Step 2: importlinter 契約**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/lint-imports` (或 `.venv/bin/python -m importlinter.cli lint`)
Expected: 0 broken contracts(含 "Bawan portfolio layers are forward-only" 與 "Bawan portfolio core never imports other domains")。

- [ ] **Step 3: portfolio 領域測試**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio tests/contract -q`
Expected: 全 PASS。

- [ ] **Step 4: 全量 suite**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests -q -m "not integration"`
Expected: 全 PASS(deselected integration)。基線:之前 3413 passed + 本次新增(約 +15)。

- [ ] **Step 5: Integration(可選,環境允許時)**

Run: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests -q -m integration`
Expected: 全 PASS(基線 212 passed / 8 skipped)。

- [ ] **Step 6: 最终 commit(若有 format 修正)**

```bash
git add -A
git commit -m "chore(portfolio): risk persistence regression fixes"
```

---

## Self-Review 對照設計文件

| 設計要求 | 落點 |
|---|---|
| pf_risk_snapshots append-only + (portfolio_id, captured_at) 趨勢查詢 | Task 2 表(captured_at index;复合趨勢 index 留給 Phase 2 實際查詢需求,單一 index 已够 Phase 1) |
| pf_risk_alerts UniqueConstraint 4 欄 + upsert | Task 2 表 + Task 3 upsert_risk_alerts |
| ack 重置僅 warning→critical | Task 3 upsert_risk_alerts ack_reset 條件 + 測試 |
| 3 工具讀寫分離 hint | Task 6 annotations(list=read, save/ack=write) |
| threshold 來自 PortfolioSettings 不硬編碼 | 計算复用既有 service_risk.get_risk_dashboard/get_risk_alerts(已讀 settings),本計劃新碼無新閾值 |
| target_key 從 details 萃取 | Task 4 _extract_target_key(ticker→sector→position_id→"portfolio") |
| Phase 2 接口留 | snapshot 表含 VaR/total_value 序列;beta 資料源未建(設計已註明 #4 前置) |

**型別一致性檢查:** RiskSnapshotSaved 欄位(Task 1 定義)↔ service.py _write 回傳(Task 5)↔ 工具 model_dump(Task 6)— 一致。RiskAlertRecord ↔ _row_to_alert_record(Task 3)— 一致。service 方法名 save_risk_snapshot/get_alert_history/acknowledge_risk_alert ↔ StubService(Task 6)— 一致。data 函數名 insert_risk_snapshot/upsert_risk_alerts/list_alert_history/acknowledge_alert ↔ service import(Task 5)— 一致。
