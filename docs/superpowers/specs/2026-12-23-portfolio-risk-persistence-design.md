# Portfolio 風險持久化設計(Phase 1:#1 RiskSnapshot + #5 RiskAlert)

日期:2026-12-23
狀態:待使用者批准
範圍:bawan-mcp `bawan/portfolio/` 域;Phase 2(#3 Historical VaR、#4 beta-weighted delta)不在本期,#2 RiskConfig 已排除(PortfolioSettings 已覆蓋)。

## 意圖與為什麼

現況:風險資料全部是ephemeral——`RiskDashboard`(types.py:114)每次 `portfolio_get_risk_dashboard` 隨算隨棄;`RiskAlert`(types.py:157)docstring 明寫 "not persisted",每次 `portfolio_get_risk_alerts` 重算、離開即丟。後果:無法做風險趨勢審查(週/月漂移、超標前預警、稽核軌跡),告警沒有工作流(無歷史、無已讀、防不了重複打擾)。

來源:maverick roadmap v1 design(Domain 5: Risk Dashboard)規格項,上游 maverick 自己也未實作;bawan 比對後確認為最高價值缺口。使用者已批准分階段:#1+#5(本期)→ #3+#4(下期)。

## 目標 / 非目標 / 反目標

**目標**
1. 風險指標時間序列持久化(`pf_risk_snapshots`),支撐趨勢審查與 Phase 2 historical VaR 的資料基礎。
2. 告警持久化 + 去重 + acknowledge 工作流(`pf_risk_alerts`)。
3. 明確寫入工具,遵守 bawan 讀寫分離慣例。

**非目標**
- #2 RiskConfig per-user JSON 欄位(PortfolioSettings env-var 已覆蓋全部閾值)。
- #3 Historical VaR、#4 beta-weighted delta(Phase 2;本期只留介面)。
- Scheduler 自動快照(A3):未來薄加法,service 方法可被排程 job 直接呼叫,本期不做。
- 告警升級路徑、外部通知管道(僅 ack 工作流)。

**反目標**(技術上能做但失敗的做法)
- 把寫入藏在 read 工具內(違反 registry.py:30 的 readOnlyHint 承諾)。
- 去重規則吞掉惡化中的告警(風險盲點)。
- 表膨脹(重複告警洗版)。

## 約束

- 持久化用 SQLAlchemy Core(`data.py` 的 `Table`/`MetaData` 模式,非 ORM declarative);`pf_` 表字首、`Uuid` pk、FK `ON DELETE CASCADE`。規格檔案假設的 "UserPortfolio ORM model" 在 bawan 不存在,不得引用。
- 工具命名 `portfolio_*` 字首;讀寫分離;hint 標記走 `platform/registry.py`。
- `RiskAlert` 無 target 欄位(只有 alert_type/severity/message/details)→ 去重 target 需從 `details` dict 萃取。
- 所有閾值來自 `PortfolioSettings`(env `PF_RISK_*`,config.py:26-65),新程式碼不得硬編碼。
- Python ≥3.12;ruff line-length=100;測試放 `tests/unit/`。

## Approaches(對話中已選定:A1 + B1)

**決定 A:快照觸發**
- **A1 明確寫入工具(選定)**:新 MCP tool 呼叫時持久化。符合讀寫分離;無隱藏副作用。
- A2 dashboard 自動存(否決):違反 read-only 慣例,重複呼叫洗爆表。
- A3 排程 job(延後):SchedulerService 存在(scheduler/tools.py),可作為未來薄加法呼叫同一 service 方法。

**決定 B:告警語義**
- **B1 每日去重 + ack(選定)**:同 (portfolio, alert_type, target, 日期) 一天一列,更新最新值;ack 旗標工作流。
- B2 全歷史(否決):一週重複告警 = 7 列,list 被洗版。
- B3 未閉合模型(否決):未 ack 時吞掉新告警,「昨天未 ack、今天惡化」成為風險盲點。

## 設計

### 表 1:`pf_risk_snapshots`(append-only)

| 欄位 | 型別 | 備註 |
|---|---|---|
| id | Uuid pk | default uuid4 |
| portfolio_id | Uuid FK pf_portfolios.id CASCADE | index |
| captured_at | DateTime(timezone=True) | index;趨勢查詢用 (portfolio_id, captured_at) |
| total_value | Numeric(20, 4) | RiskDashboard.total_value |
| max_sector_pct | Numeric(8, 4) | |
| portfolio_var_95 | Numeric(20, 4) | |
| portfolio_var_99 | Numeric(20, 4) | |
| total_pnl | Numeric(20, 4) | |
| position_count | Integer | |
| sector_concentration | JSON | dict[str, float] 原樣儲存 |

Append-only:每次 capture 插入新列(不自動去重)——capture 是明確使用者動作,保留日內多次變化;趨勢分析取每日末列或全序列由查詢端決定。

### 表 2:`pf_risk_alerts`(每日去重 upsert + ack)

| 欄位 | 型別 | 備註 |
|---|---|---|
| id | Uuid pk | |
| portfolio_id | Uuid FK CASCADE | index |
| alert_type | String(50) | concentration/sizing/drawdown/correlation… |
| target_key | String(100) | 去重鍵一部分;萃取規則見下;default "portfolio" |
| alert_date | Date | 去重鍵一部分(本地日期) |
| severity | String(20) | warning/critical |
| message | Text | 最新一次 |
| details | JSON | 最新一次 details dict |
| created_at / updated_at | DateTime(tz) | |
| acknowledged_at | DateTime(tz) nullable | |
| acknowledged_by | String(100) nullable | |

UniqueConstraint(`portfolio_id`, `alert_type`, `target_key`, `alert_date`)。

**target_key 萃取**(builder 實作細節):`str(details.get("ticker") or details.get("sector") or "portfolio")`,截斷 100 字元。

**Upsert 語義**(碰撞時):更新 severity/message/details/updated_at;**ack 重置規則:僅 severity 升級(warning→critical)時把 acknowledged_at/acknowledged_by 設回 NULL 重新浮現**,其餘保持已讀(防同日重複打擾)。SQLite 用既有 `sqlite_insert` on_conflict 模式(data.py 已 import)。

### 工具(3 個新)

1. `portfolio_risk_snapshot_save(portfolio_name)` — **write**:算 dashboard + generate_alerts → 同一 transaction 內 append snapshot + upsert alerts。回傳 capture 摘要(snapshot id、告警新增/更新/去重計數)。
2. `portfolio_risk_alerts_list(unacked_only, date_from, date_to, alert_type, severity, limit)` — **read**:查歷史,日期 desc。與既有 ephemeral `portfolio_get_risk_alerts` 並存(後者即時算,前者查持久化歷史)。
3. `portfolio_risk_alert_acknowledge(alert_id, acknowledged_by)` — **write**:設 acknowledged_at=now。

檔案放置:新工具放新檔 `tools_risk.py`(跟隨 tools.py/tools_journal.py 拆分慣例),`register_tools` 入口註冊。

### Service 層(`service_risk.py` 新方法)

- `save_risk_snapshot(portfolio) -> RiskSnapshotSaved`
- `list_alert_history(filters) -> AlertHistoryResult`
- `acknowledge_alert(alert_id, acknowledged_by) -> RiskAlertRecord | None`

### Types(新 Pydantic 模型)

`RiskSnapshotSaved`(capture 結果摘要)、`RiskAlertRecord`(持久化列,含 id/ack 欄位)、`AlertHistoryResult`(list 載體,跟隨 `RiskAlertsResult` 模式)。

### 測試(tests/unit/)

表 CRUD;同日重複 capture 去重 upsert;severity 升級 ack 重置 vs 未升級保持已讀;ack 工作流(idempotent、不存在 id);工具註冊 + hint 標記(read 工具 readOnly、write 工具非 readOnly);閾值 propagation from settings。跟隨 test_db.py 的 in-memory sqlite 模式。

## 留給 builder 的決定

- target_key 萃取的邊界 case(details 缺 ticker/sector 時的實際 key 選擇)。
- `portfolio_risk_snapshot_save` 回傳 payload 的確切欄位。
- snapshot+alerts 同一 transaction 的 session 邊界寫法(跟隨 data.py 既有 session 管理模式)。
- `tools_risk.py` 的 register 函式簽名對齊既有 `register(registrar: ToolRegistrar)` 模式。

## 規模估計

data.py +~50 行、service_risk.py +~150 行、tools_risk.py +~150 行、types.py +~60 行、tests +~300 行。**Small change**——短設計檔案即本檔案。

## Phase 2 介面(本期不實作)

- **#3 Historical VaR**:讀 `pf_risk_snapshots` 的 VaR/total_value 序列(或 ledger `portfolio_snapshot_values` 的 holdings 序列算 returns);與 parametric VaR 互補,捕捉 TW 市場漲跌幅限制/肥尾。
- **#4 beta-weighted delta**:`market_data/types.py:64 TradingStats.beta` 欄位存在但全 codebase 無填充邏輯——需先建 beta 資料源(對基準迴歸);基準應-local化為 TWSE 加權指數/0050(規格原文的 SPY 不適用)。