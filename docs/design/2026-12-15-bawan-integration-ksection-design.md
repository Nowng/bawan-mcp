# 收驗.follow-up 設計 — B Integration gate（live）＋ C K-section 擴充（15 支）

日期：2026-12-15  狀態：**待批准（brainstorming gate）** — 使用者已口頭核准方向（m10857「ok」），本檔案為正式書面稿，審定前不寫任何程式碼。
上游：`2026-12-15-bawan-final-closeout-report.md` §6 殘留事項 B／C、
`2026-12-12-bawan-implementation-design.md:22,:76`（integration gate＝「另一道門、可選」）、
`FEATURE-MAP.md` K 節（:151「全部保留」、:157-166「twsemcp 全部 272 支」）。
使用者裁示：m10755「繼續進行 B 和 C」、m10825「2」（C＝選項 2：擴充到 15 支）、m10836「B」（B 首輪範圍＝全部來源）。

---

## 0. 意圖與 why

Closeout A 已閉環（237 nodes 全 confirmed、2,745 tests passed、drift 根因修復、dossier 重產）。收驗報告 §6 列了兩項**非阻塞殘留**，使用者決定兩者都執行：

- **B — Integration gate（live 測試層）**：bawan 所有 source family 與 research provider **本來就是真實 live client**（canned 層只存在於 `tests/`）。缺的不是 adapter，而是「打真實 API、抓上游欄位漂移」的測試層。canned 測試能驗證 parse 邏輯，**驗證不了上游今天有沒有改欄位／改端點**。
- **C — K-section 擴充（15 支 never-spec'd 工具）**：FEATURE-MAP K 節「全部保留」，但參考版 TWSE 表裡有 **15 支 `ListToolSpec` 專案從未被 spec、也從未移植**——正是 P3e 移植裁決 **R1** 明確延後的殘留項。本項把它們補齊，讓 K 節 coverage 真正完整。

兩項**互相獨立**、可平行或接續執行；共用同一份設計稿以便一次審閱。

---

## 1. B — Integration gate（live 測試層）

### 1.1 目標

新增一層 **live／integration 測試**，打真實上游 API，驗證：
1. bawan 的 HTTP client 仍能打通（端點活著、HTTP 契約未變）。
2. **上游欄位未漂移**（response 仍含每支工具解析的欄位）——這是 canned 測試做不到的。

### 1.2 範圍（使用者選「B＝全部」）

**全部 10 個 source family ＋ FinMind／Anue research provider**：

| # | family | live 端點（示例） | 認証 |
|---|--------|------------------|------|
| 1 | TWSE（網站 feed） | `www.twse.com.tw/exchangeReport/STOCK_DAY` | 公開 |
| 2 | TWSE（openapi） | `openapi.twse.com.tw/v1` | 公開 |
| 3 | TPEx | `www.tpex.org.tw` | 公開 |
| 4 | MOPS | `mops.twse.com.tw/mops/api`＋legacy `mopsov` | 公開 |
| 5 | MIS 即時 | `mis.twse.com.tw/stock/api/getStockInfo.jsp` | 公開 |
| 6 | TDCC | `tdcc.netinfo`＋opendata（SYNCHRONIZER_TOKEN cookie） | 公開 |
| 7 | NDC | `ws.ndc.gov.tw`（ZIP/CSV） | 公開 |
| 8 | CBC | `cpx.cbc.gov.tw`（匯率） | 公開 |
| 9 | SITCA | `sitca` ASP.NET postback | 公開 |
| 10 | TAIFEX | `www.taifex.com.tw` CSV＋openapi | 公開 |
| + | FinMind provider | `api.finmindtrade.com/api/v4` | **需 `FINMIND_API_TOKEN`** |
| + | Anue provider | `api.cnyes.com`（公開 JSON） | 公開 |

### 1.3 設計（4 個必要元件）

1. **Marker 註冊** — `bawan-mcp/pyproject.toml` `markers` 新增 `integration`（live API 測試）；保留 `addopts = "-m 'not integration'"`（:57），讓 live 測試**預設排除、opt-in 才跑**（`pytest -m integration`）。沿用現有 `offline`/`redis` marker 模式（:53-56）。
2. **`block_network` 範圍化** — 改 `bawan-mcp/tests/conftest.py:15-26` 的 autouse fixture：讓它**跳過標記 `integration` 的測試**（其餘 2,747 顆 offline 測試仍硬性封鎖網路，維持 hermetic）。
3. **`fetch_or_skip` helper** — 移植參考版 `TWSEMCPServer/tests/helpers.py:83` 模式：打 live client，**瞬時 5xx／連線錯誤 → skip**（上游暫態故障不報紅），**404／欄位 shape 漂移 → fail**（真實回歸）。
4. **Live 欄位漂移檢查** — 新開 `bawan-mcp/tests/integration/` tier，模做參考版 `tool_field_dependencies.py`：對每個 family 斷言 live response 仍含該工具鏈解析的欄位。

### 1.4 非目標 / anti-goals

- ❌ **CMoney**：正式**排除**。bawan 與兩個參考版**從頭到尾都沒有** CMoney 實作；P4e 已用 **MOPS major_news** 取代 TW 新聞來源。此決定寫進本設計＋ledger。
- ❌ **`APIConfig` env 覆蓋**：列為**可選／獨立後續項**，不納入 B 核心。bawan 現為硬編碼常數（`platform/api_client.py:43` `BASE_URL`），參考版是 env 驅動（`utils/config.py:14`）；改 env 驅動會擴散到所有 family，超出「補測試層」範圍。若要做，另開工。
- ❌ 不改任何 source family 的 client 實作（它們已是 live，B 只加測試）。
- ❌ 不讓 live 測試進 default CI 路徑（維持 opt-in，避免 flaky 上游拖垮 regression suite）。

### 1.5 硬性約束 — Secrets 與環境

- **FinMind**：僅經 `FINMIND_API_TOKEN` env 讀取；**未設定 → 該 live 測試 skip**（env-presence marker gate，沿用 Redis-gated 先例）。嚴禁 hard-code；日誌 redact。
- **SearXNG**（若納入）：`SEARXNG_BASE_URL` 未設定 → skip。
- 其餘 family 與 Anue 為公開端點，無 secret。
- live 測試**絕不寫死 token/key 進 fixture**。

### 1.6 方案取捨

| 方案 | 內容 | 結論 |
|---|------|------|
| **A（採用）** | 加 marker＋範圍化 block_network＋fetch_or_skip＋tests/integration/ 漂移層 | 補齊 live 驗證、不動 client、offline 仍 hermetic ✅ |
| B | 把現有 offline 測試改成打 live | ❌ 摧毀 hermetic 性、上游暫態故障會報紅、無法 CI |
| C | 只做高價值 5 family | ❌ 使用者選「全部」；且部分 family（NDC/CBC）漂移風險雖低但覆蓋成本小 |
| D | 順代把 APIConfig 改 env 驅動 | ❌ 擴散面大、超出測試層範圍；列為獨立後續項 |

### 1.7 任務分解（實作前另出 impl-map＋porting-contract trio）

- **B-1**：pyproject marker 註冊＋`block_network` 範圍化＋`fetch_or_skip` helper（＋helper 自身單元測試：skip/fail 分流）。
- **B-2**：`tests/integration/` tier 骨架＋conftest（integration marker、env-gate）＋first family（TWSE openapi）漂移測試跑通。
- **B-3**：其餘 family 漂移測試逐一補上（TPEx/MOPS/MIS/TDCC/NDC/CBC/SITCA/TAIFEX）。
- **B-4**：FinMind/Anue provider live 測試（env-gate）＋CMoney 排除決定寫入 docs/ledger。
- **B-5**：收尾 — `pytest -m integration` 全跑一輪、記錄結果、ledger＋store notes。

---

## 2. C — K-section 擴充（15 支 never-spec'd 工具）

### 2.1 Recon 結論（ground truth）

15 支**全部**是 `ListToolSpec` 表專案，全走同一條通用 `fetch_data(endpoint)` 路徑：

- **15/15 都是 SIMPLE**：零新 source module、零新 parser、零 scraping、零 session/state。
- bawan `TWSEAPIClient` 的 `BASE_URL` 與參考版**完全一致**（`https://openapi.twse.com.tw/v1`），`fetch_data` 為 base-relative 通用 fetcher → **底層管線 100% 現成，15 支全部 drop-in**。
- 全部為 **TWSE OPENAPI dataset**；**無** TPEx/MOPS/網站 involvement。
- 兩個 spec store 對這 15 支**零節點**（兩種獨立 grep 確認：端點碼 0 hits、工具名 0 hits）。
- 這 15 支正是 P3e 裁決 **R1**（`bawan/p3e-impl-map.md:16-21`）明確延後的殘留項。

### 2.2 15 支工具清單（端點 → 目標模組）

**Group A → `bawan-mcp/bawan/market_data/trading/market.py`**（參考 `TWSEMCPServer/tools/trading/market.py` `SIMPLE_LIST_TOOLS` :18）：

| # | 工具名 | 端點 | filter |
|---|--------|------|--------|
| 1 | `get_stocks_no_price_change_first_five_days` | `/exchangeReport/TWT88U` | Name |
| 2 | `get_suspended_day_trading_history` | `/exchangeReport/TWTBAU2` | Name |
| 3 | `get_cross_market_trading_info` | `/exchangeReport/MI_INDEX4` | —（無 filter） |
| 4 | `get_odd_lot_trading_quotes` | `/exchangeReport/TWT53U` | Name |
| 5 | `get_suspended_trading_stocks` | `/exchangeReport/TWTAWU` | Name |
| 6 | `get_block_trades_monthly` | `/block/BFIAUU_m` | —（無 filter） |
| 7 | `get_block_trades_yearly` | `/block/BFIAUU_y` | —（無 filter） |
| 8 | `get_first_listed_foreign_stocks_daily` | `/exchangeReport/STOCK_FIRST` | Name |
| 9 | `get_stock_price_changes` | `/exchangeReport/TWT84U` | Name |

**Group B → `bawan-mcp/bawan/market_data/company/basic_info.py`**（參考 `TWSEMCPServer/tools/company/basic_info.py` `SIMPLE_LIST_TOOLS` :49；需移植 3 個小 formatter `_fmt_ownership_change`/`_fmt_cumulative_voting`/`_fmt_proposal_exercise`）：

| # | 工具名 | 端點 | filter |
|---|--------|------|--------|
| 10 | `get_companies_with_ownership_changes` | `/opendata/t187ap24_L` | 公司名稱 |
| 11 | `get_companies_ownership_changes_business_scope` | `/opendata/t187ap26_L` | —（無 filter） |
| 12 | `get_companies_ownership_changes_business_scope_trading` | `/opendata/t187ap27_L` | —（無 filter） |
| 13 | `get_company_ceo_dual_role` | `/opendata/t187ap33_L` | 公司名稱 |
| 14 | `get_companies_cumulative_voting` | `/opendata/t187ap34_L` | 公司名稱 |
| 15 | `get_company_shareholder_proposal_exercise` | `/opendata/t187ap35_L` | 公司名稱 |

### 2.3 設計決策（使用者已核准，m10857）

| # | 決策 | 選定 | 理由 |
|---|------|------|------|
| (a) | spec 表放哪 | **每模組新列表**（如 `TRADING_MARKET_EXTRA_TOOLS`／`COMPANY_BASIC_INFO_EXTRA_TOOLS`，命名留給 builder） | P3e R1 先例：「只 copy 指定項進新列表、勿 wholesale-copy 原表、勿動 `P3E_LIST_TOOLS`」 |
| (b) | 是否補第 16 支 `/block/BFIAUU_d` `get_block_trades_daily` | **維持 15 支** | 不在使用者選的 15 支內；bawan `chips/block_trades_detail.py` 已涵蓋每日鉅額**網站** feed（端點不同），補入會混淆範圍 |
| (c) | spec 節點粒度 | **15 個單工具節點** | P3e 先例（`bawan.marketdata.suspended-day-trading-announcement` 模板） |

### 2.4 移植與測試模式

- **移植**：byte-verbatim 抄 15 個 `ListToolSpec` 專案＋3 個 formatter，接**現有** `register_tools` 工廠迴圈（先例 `bawan/market_data/company/listing.py:65,101-102`：`for spec in LIST: create_list_tool(mcp, spec, client)`）。
- **Factory 現成**：`bawan/platform/factory.py` `ListToolSpec(...)`＋`create_list_tool(...)`（含 `with_name_filter`/`without_name_filter` 兩路徑、`format_list_response` render pipeline）——與參考版 byte-compatible。
- **測試**：
  - 註冊測試：擴充 `tests/contract/test_trading_market.py`（10→19）＋`test_company_basic_info.py`（12→18）的 tool-name 集合斷言。
  - 行為測試：~15 顆，套 P3e spec-table 模板（`test_company_basic_info.py:331-395`）：render＋empty（`MSG_NO_DATA`）＋name-filter/no-match（`MSG_NO_MATCHING_DATA`）＋paging（`offset` footer／`MSG_OFFSET_OUT_OF_RANGE`）。用 `tests/helpers` `scripted_server` canned `(status, body)`。
  - 無硬編碼 tool-count 需更新（`test_server_skeleton.py` 無、`test_tool_registration.py` 只斷言 source keys）；新 total 預計 **167 → 182**（若 probe 有記 "164→167" 沿革則同步）。

### 2.5 Spec authoring（wagui 工作流程）

- 15 個單工具節點，模板＝`bawan.marketdata.suspended-day-trading-announcement`：frontmatter（`id`/`type: requirement`/`ears`/`status`/`nature`/`origin`/`confidence`/`title`/`sources`〔含 sha256 digest〕/`review`）＋EARS 句＋可選 `Derives from twsemcp.*` 行。
- **來源引用**：`TWSEMCPServer/tools/trading/market.py:19-24` 等（各專案行號）＋`basic_info.py:58-99`，逐一算 sha256 digest。
- 流程：**spec-author（先）→ review → confirm → 才 port**（spec-first 紀律，對齊 R1；不先寫程式）。
- store：`../../../.wagui/stores/bawan/specs/requirements/`（現 230 檔 → 245 檔）。

### 2.6 非目標 / anti-goals

- ❌ 不動 `P3E_LIST_TOOLS`（R1）。
- ❌ 不補 `/block/BFIAUU_d`（決策 b）。
- ❌ 不改 factory/client（15 支純 reuse）。
- ❌ 不碰已移植的 40 支 K 工具（本項只補 15 支缺口）。

### 2.7 任務分解（實作前另出 impl-map＋porting-contract trio）

- **C-1**：spec-author 15 個單工具節點（digest＋EARS）→ review → confirm（wagui store）。
- **C-2**：port Group A 9 支進 `market_data/trading/market.py`（新列表＋formatter 複用）＋接工廠＋註冊測試。
- **C-3**：port Group B 6 支進 `market_data/company/basic_info.py`（新列表＋3 formatter）＋接工廠＋註冊測試。
- **C-4**：~15 顆行為測試（render/empty/filter/paging）。
- **C-5**：收尾 — `build_server()` zero-warning 檢查＋tool count probe＋ledger＋store notes＋FEATURE-MAP 標記。

---

## 3. 兩項的依賴與順序

- **完全獨立**：B 動 `tests/`＋`pyproject.toml`，C 動 `bawan/market_data/**`＋spec store。無共用檔案衝突（唯 `pyproject.toml` 只有 B 碰）。
- **建議順序**：先 **C**（spec-first、純新增、風險低、一天內可閉環）→ 再 **B**（測試層、需逐 family 跑 live、依賴環境 token）。或平行（C 走 wagui spec 流程、B 走 pytest 流程，互不阻塞）。

## 4. 留給實作者（builder）決定的事

- **B**：integration tier 的目錄結構（單層 `tests/integration/` vs 每 family 子檔）、每個 family 斷言哪些欄位、live 測試是否平行化、`fetch_or_skip` 的 retry/backoff 細節。
- **C**：新 spec 列表的精確命名、是否在聚合節點補 `Derives from` 行、3 個 formatter 的截斷/空值邊界、行為測試的 canned payload 取材。
- 兩者皆須遵守：**spec-first（C）、hermetic offline（B）、secrets 只經 env、不 hard-code**。

## 5. 驗收標準（green-or-blocked）

- **B**：`pytest -m integration` 在 token 齊全環境下全綠（或明確 skip 原因）；`pytest`（default，not integration）仍 2,747 顆全綠、0 failed；`block_network` 對 offline 測試仍生效。
- **C**：15 個 spec 節點全 confirmed；`build_server()` 列出 182 支工具、0 warning；註冊測試 market 19／company 18 透過；~15 顆行為測試全綠；full suite 0 failed。