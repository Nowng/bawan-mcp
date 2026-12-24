# P4e 設計 — research providers：SearXNG 保留＋FinMind／Anue 新增＋service 接線

日期：2026-12-15（修訂版 v2，反映使用者裁示 m09877）　狀態：待批准（brainstorming gate）
上游：`2026-12-15-bawan-p4-ledger.md`（P4a–P4d 已閉環）、`FEATURE-MAP.md` H 節決策 #2
（2026-12-15 修訂）、`bawan-mcp/bawan/p4-porting-contract.md` §0 AMENDMENT＋§7 RULING OUTCOME。

## 變革記錄（2026-12-15 修訂）

原裁定（2026-12-15 上午）：「providers 換成臺股專屬，Exa/SearXNG 取消」。
**使用者修正**：「SearXNG 保留不要移除，因為 SearXNG 也能搜尋新聞；FinMind、Anue 兩個
來源作為**新增**來源。」 → 本設計 v2：

- **SearXNG：保留**（verbatim port，self-hosted、無 key；`SEARXNG_BASE_URL` env 設定已存在於
  `bawan/research/config.py:105-112`，含 `SearchBackend = Literal["exa","searxng"]`）。
- **FinMind／Anue：新增來源**（新寫 Python client），不取代任何現有 provider。
- **Exa：維持取消**（使用者僅保留 SearXNG，未提 Exa；若理解有誤請更正）。
- CMoney SOAP：維持不做。

## 意圖與why

P4b 已把 research agent 圖架構移植進 bawan，但 `providers/` 只有 `__init__.py`＋
`scoring.py`。P4e 補上 provider 層與 service 接線，讓研究 agent 真正可跑：

1. provider 基礎設施（`base.py` timeout 分級＋健康門，verbatim）。
2. **SearXNG provider**（保留；verbatim port，通用搜尋，可搜臺股新聞）。
3. **FinMind provider**（新增；REST＋token，`TaiwanStockNews` 等datasets）。
4. **Anue provider**（新增；公開 JSON，免 key）。
5. service 層注入＋tools `configure()`＋解除 test_init guards。

## 目標 / 非目標

**目標**
- `bawan/research/providers/base.py`：verbatim port（改 import 頭與 `ResearchSettings`
  引用；bawan `platform/http.py` 已有 `CircuitBreaker`/`CircuitOpenError`/`request_resilient`，
  實作前確認 `request_resilient`/`create_client` 匯出完備）。
- `bawan/research/providers/searxng.py`：**verbatim port**（來源
  `maverick-mcp/maverick/research/providers/searxng.py:103-154, 156-207`，spec node
  `bawan.research.provider-searxng` 已 REVIVED）。
- **FinMind client**（新寫，contract-authored）：`api.finmindtrade.com/api/v4`，
  `TaiwanStockNews` 等新聞/個股查詢；實作 `state.py:61-81` structural provider contract。
- **Anue client**（新寫，contract-authored）：`https://api.cnyes.com/media/api/v1/newslist/
  category/tw_stock` 公開 JSON（免登入）；不移植 w-dwdata-hub（npm/Node，fetchMops 需
  Chrome；MOPS endpoint bawan.sources.mops 已移植）。
- `bawan/research/service.py`：adapted port；注入 SearXNG＋FinMind＋Anue；任一 provider
  不可用→降級不炸（missing_sources 模式，對齊 synthesis contract I4）。
- research tools `configure()`＋解除 `test_init.py` BLOCKED-tier skip guards。

**非目標 / anti-goals**
- ❌ Exa（維持取消；`exa_py` probe/extra 的 re-ruling 留待 contract §7 註記處理）。
- ❌ CMoney SOAP。
- ❌ Node/npm 依賴。
- ❌ 任何 token/key 寫死在原始碼、設定預設值或測試 fixture。

## 硬性約束 — Secrets 與環境變數（使用者指定）

- **FinMind token 僅經環境變數 `FINMIND_API_TOKEN` 讀取；嚴禁 hard-code。**
  - settings 層讀取（pydantic-settings，與既有 env 模式一致）；未設定→provider 不可用→
    service 降級；錯誤訊息只說「FINMIND_API_TOKEN 未設定」；日誌 redact token。
  - 測試一律 fakes/monkeypatch；live 測試以 env 存在性 marker gate（Redis-gated 先例）。
  - 此需求同步寫入本設計、p4e-porting-contract、FEATURE-MAP（✅ 已落地）。
- **SearXNG：self-hosted，無 secret**；`SEARXNG_BASE_URL` 未設定→provider 不可用→降級。
- Anue：公開 API，無 secret。

## 方案取捨

| 方案 | 內容 | 結論 |
|---|---|---|
| **A（採用，v2 修訂）** | SearXNG verbatim 保留＋Python 直寫 FinMind/Anue client＋base.py verbatim＋service 注入 | 無新 runtime 依賴；httpx 棧一致；token 經 env |
| B | 移植 w-dwdata-hub（Node subprocess） | npm/Node 依賴；Chrome；MOPS 已覆蓋 ❌ |
| C | 等 FinMind 官方 MCP/Skill | 外部成熟度未驗證 ❌（可 future revisit） |
| ~~D（原 v1）~~ | ~~SearXNG/Exa 取消，純臺股來源~~ | **已被使用者裁示推翻（m09877）** |

## 任務分解（v2，實作前另出 impl-map＋porting-contract trio）

- **P4e-A**：`providers/base.py` verbatim port＋config 確認（`FINMIND_API_TOKEN`/
  `SEARXNG_BASE_URL` wiring）＋單元測試（timeout 分級、健康門）。
- **P4e-B**：`providers/searxng.py` verbatim port＋fakes 測試（403 formats 提示、
  time-range 對映、分數正規化）。
- **P4e-C**：FinMind client（新聞/個股、token 缺失降級、redact）＋fakes 測試＋
  env-gated live 測試。
- **P4e-D**：Anue client（newslist、UTC+8 正規化）＋fakes 測試。
- **P4e-E**：`service.py` adapted port＋tools `configure()`＋解除 test_init guards＋
  全門禁。
- **P4e-F**：檔案收尾（contract、ledger、store notes、FEATURE-MAP 已於本次修訂落地）。

## 留給實作者（builder）決定的事

- FinMind 回應→NewsArticle/搜尋結果欄位對映（content 截斷等）。
- Anue 分頁引數與頁間延遲（對齊 w-dwdata-hub 500ms 精神）。
- service 層 provider 順序（SearXNG/FinMind/Anue 聚合與 missing_sources 降級細節）。
- `base.py` 對 bawan `platform/http.py` 的 import 適配明細（§1 模式）。
