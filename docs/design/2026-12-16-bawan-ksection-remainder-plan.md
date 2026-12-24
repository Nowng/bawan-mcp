# K 節剩餘家族 — 移植評估與計畫（2026-12-16）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 補齊 K 節實際殘留的工具缺口（經執行時列舉證實，非 FEATURE-MAP 舊註記），使 bawan 與 reference 在公司資訊面達成完整等價。

**Architecture:** 沿用 KF-C 移植模式：spec 節點先行（store 人工確認閘）→ verbatim-class 位元組精確複製（僅 import 行＋ mandated header comment 可異）→ 新 `EXTRA_*` 清單＋註冊迴圈接線（不改 factory/client）→ 契約測試擴充＋行為測試（spec-table 模板）→ 檔案/ledger 收尾。

**Tech Stack:** Python 3.12+ / uv / FastMCP / pytest（contract+unit+integration 三層）/ wagui spec store（`.wagui/stores/bawan`）。

**Spec:** 本檔案即評估＋設計（無獨立設計檔案）。約束檔案：`bawan-mcp/bawan/followup-ksection-porting-contract.md`（§0 fidelity 規則、§4 接線、§5 測試、§6 gates — 全部沿用）。

## 評估（2026-12-16，執行時列舉 ground truth）

方法：兩側 server 實際 build（`TWSEMCPServer/.venv/bin/python` import server / `bawan-mcp/.venv/bin/python` `build_server()`），`await mcp.list_tools()` 取 `t.name` 集合比較（指令碼 `/tmp/enum_tools.py`，結果 `/tmp/ref_tools.json`、`/tmp/bawan_tools.json`）。

**結果：ref=177 支、bawan=182 支；bawan 獨有 46 支全部為 maverick-native（backtesting/portfolio/research/screening/technical）；ref 有而 bawan 缺 41 支。**

### 使用者指定 9 家族現況（全部實地驗證）

| 家族 | 狀態 | bawan 位置 |
|------|------|-----------|
| 新聞 | ✅ 已移植 | `market_data/company/news.py:18` get_twse_news、`:65` get_twse_events；`market_data/mops/major_news.py:111` |
| ESG | ⚠️ **部分（真缺口）** | 僅 `P3E_COMPANY_TOOLS` L_9（`market_data/company/esg.py:11-13`）＋3 支自訂篩選（`:26,:50,:84`）；**19 支 CompanyToolSpec 未移植** |
| 上市作業 | ✅ 已移植 | `market_data/company/listing.py:66-88`（4 支全） |
| 股息 | ✅ 已移植 | `market_data/market/simple.py:48` get_dividend_rights_schedule（ref `tools/trading/dividend_schedule.py` 僅 26L/1 支）；twt49u/ex_daily_q gateway 已移植；另有 bawan-native `mops/dividend.py:68` |
| 權證 | ✅ 已移植 | `market_data/trading/warrants.py` 4 支同名（`:29,:51,:68,:75`） |
| IEL | ✅ 已移植 | `market_data/market/simple.py:82` bond_redemption＋`:93` holiday_schedule |
| 法說會 | ✅ 已移植 | `market_data/mops/investor_conference.py:28` |
| 上櫃估值 | ✅ 已移植 | `market_data/otc/valuation_holdings.py:29/:64`＋注意/處置股 `otc/trading_halt.py:18/:49` |
| 市場快照 | ✅ 已移植 | `market_data/services/market_snapshot.py:98`（P2a C1；screening/portfolio 消費中） |

→ **`FEATURE-MAP.md:161` 的「K 節其餘家族…仍未移植」註記已過時/錯誤**（8/9 家族早已於 P2a–D/P3/P4 移植；KF-C 又補 15 支 ListToolSpec）。需修正。

### 41 支缺口精確分類（依 ref 定義檔案）

| 分類 | 支數 | 決策狀態 |
|------|-----|---------|
| `tools/company/esg.py` SIMPLE_ESG_TOOLS（L_8/L_19/L_13/L_16/L_20/L_17/L_15/L_18/L_14/L_12/L_11/L_10/L_7/L_6/L_5/L_4/L_3/L_2/L_1） | 19 | **P2a 衝突#1 明示延後**（`2026-12-12-bawan-p2-ledger.md:70`；`tests/contract/test_company_esg.py:8` docstring）→ 本次要補的核心 |
| `tools/company/basic_info.py`（consolidated_director/supervisor_compensation、daily_insider_trades_preannounced/untransferred、director/supervisor_compensation、governance_regulations、information_disclosure_violations、major_shareholders(t187ap02_L)、sec_regulatory_penalties、public_company_profile(t187ap03_P)） | 11 | **P2a 衝突#1 明示延後**（`test_company_basic_info.py:10-11`）→ 維持延後，除非使用者另行裁示 |
| `tools/broker.py`（get_broker_* ×8＋get_brokers_offering_regular_investment；9 支 ListToolSpec） | 9 | **無任何記錄**（非衝突#1、非排除裁示；K 節原文「全部保留」）→ 需使用者裁示 |
| `tools/company/financials.py`（get_company_financial_reports_supervisor_acknowledgment） | 1 | P2a 衝突#1 延後（`test_company_financials.py:9-10`）→ 需使用者裁示（與 ESG 同機制，建議併入） |
| `tools/trading/market.py`（get_block_trades_daily） | 1 | **明示排除**（m10825「2」；`FEATURE-MAP.md:160`）→ 不動 |

### 決策點（開工前需使用者裁示）

- **Q1（ESG 19）**：全數 19 支移植（建議；含 L_20/L_17/L_15 —— 這 3 個 endpoint 雖已被 3 支自訂篩選工具讀取，但 ref 本身也把它們列為獨立工具，工具名不衝突，fidelity 優先），或只補 16 支跳過重複 endpoints？
- **Q2（financials ×1）**：建議併入（同一 CompanyToolSpec 機制、成本約一個 step）。
- **Q3（broker ×9）**：移植或記錄排除裁示？K 節原文「全部保留」且無排除記錄，建議移植（ListToolSpec 模式與 KF-C 相同、獨立新模組）；若否，把裁示寫進 ledger。
- **Q4**：修正 `FEATURE-MAP.md:161` 過時註記（建議，隨收尾任務）。

## Global Constraints

- Reference 樹（`TWSEMCPServer/`）為 READ-ONLY oracle；verbatim-class 位元組精確複製，僅許 import 行與 mandated header comment 差異；發現 entry 有問題→STOP 回報，不得自行修正（contract §0）。
- 接線只用新 `EXTRA_*` 清單＋迴圈；不改 factory/client/registry（contract §4/§7）。
- spec 節點先於程式碼，citations 驗證 passRate 1.0，人工確認閘（contract §3；store 操作：`store_open` 需 `sourceRoot=/mnt/md0/raid0_home/sensei/works/stock`）。
- 測試指令：`cd bawan-mcp && PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest -q`（lint-imports 需在 PATH）；integration 預設排除。
- 每個任務結尾 conventional commit（orchestrator inline 執行慣例）。

## Review Focus

- t187ap46_L_* live schema 漂移（欄位改名/端點下線）→ Task 6 可選 integration smoke（fetch_or_skip）捕捉。
- 空資料路徑（`MSG_NO_DATA`／空字串回傳）→ Task 3 行為測試逐支涵蓋。
- 其他模組的 tool-name 集合/數量斷言被新註冊打破 → Task 2 契約測試更新＋Task 5 full-suite gate。
- 中文描述/endpoint 順序的 verbatim 偏差 → Task 2 diff 自檢步驟（diff 輸出貼進報告）。
- import 契約（lint-imports）→ 每任務 gate。

---

### Task 1: Spec 節點（store，人工確認閘）

**Files:**
- Create（store）: `../../../.wagui/stores/bawan/specs/…`（經 wagui spec 工具，非直接寫檔）

- [ ] Step 1: 為 ESG-19 批次建立 spec 節點（type=impl-note 或沿用 KF-C 批次慣例），body 含 EARS 敘述＋逐支 endpoint/name，sources 引用 `TWSEMCPServer/tools/company/esg.py:9-49`（digest 用 wagui convention：LF、逐行 trimEnd、join、sha256）
- [ ] Step 2: `wagui_wg_verify_citations` 全綠（passRate 1.0）後 transition 至 under_review，請使用者確認（confirm/reject 走 review_submit）
- [ ] Step 3: 若 Q2/Q3 裁定為「移植」，各加一個節點（financials-1 引用 `tools/company/financials.py` 對應行；broker-9 引用 `tools/broker.py:9-…`）

### Task 2: ESG-19 移植＋契約測試

**Files:**
- Modify: `bawan-mcp/bawan/market_data/company/esg.py`（新 `EXTRA_COMPANY_TOOLS` 清單＋第二註冊迴圈）
- Modify: `bawan-mcp/tests/contract/test_company_esg.py`（docstring 移除「remainder deferred」、`EXPECTED_TOOLS` 4→23、docstring 記錄 KF-D 範圍裁示）

**Interfaces:**
- Consumes: `platform/factory.py` `CompanyToolSpec(endpoint, name, description)`、`create_company_tool(mcp, spec, client)`（factory.py:29/:74）
- Produces: 23 支註冊工具（3 custom＋L_9＋19 新）；`EXTRA_COMPANY_TOOLS: List[CompanyToolSpec]`（esg.py，供後續任務/測試引用）

- [ ] Step 1: 先寫失敗測試 — 擴充 `EXPECTED_TOOLS` 至 23 名（19 支名稱照 ref esg.py:10-48）＋`len` 斷言；跑 `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/contract/test_company_esg.py -q` 確認 FAIL（缺 19 名）
- [ ] Step 2: 於 `esg.py` 新增 `EXTRA_COMPANY_TOOLS`，19 個 entry 自 ref esg.py **逐字複製**（每 entry 附 header comment 標 ref 行號，仿 P3E_COMPANY_TOOLS :10 格式）；`register_tools` 末尾加 `for spec in EXTRA_COMPANY_TOOLS: create_company_tool(mcp, spec, _client)`
- [ ] Step 3: fidelity 自檢：對每支 entry `diff <(sed -n '<ref起>,<ref訖>p' TWSEMCPServer/tools/company/esg.py) <(sed -n '<land起>,<land訖>p' bawan-mcp/bawan/market_data/company/esg.py)` 必須為空（僅 header 行外）；diff 輸出全數貼進任務報告
- [ ] Step 4: 契約測試綠；`lint-imports` 0 broken；scoped ruff 無新增問題
- [ ] Step 5: Commit（如 `feat(esg): port 19 SIMPLE_ESG_TOOLS entries (KF-D1)`）

### Task 3: ESG-19 行為測試

**Files:**
- Modify: `bawan-mcp/tests/contract/test_company_esg.py`（spec-table 模板，仿 KF-C4/`test_company_basic_info.py:331-395`）

- [ ] Step 1: 每支新工具 2 顆：happy（`scripted_server((200, body, "application/json"))`，body 用該端點真實欄位名的 canned data）＋empty（`MSG_NO_DATA`／空回傳，與 ref `create_company_tool` 路徑一致）
- [ ] Step 2: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/contract/test_company_esg.py -q` 全綠
- [ ] Step 3: full-suite gate：`PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest -q` 0 failed（基數 2,818 passed/0 failed/1 skipped/193 deselected/1 xfailed）
- [ ] Step 4: Commit（`test(esg): KF-D2 behaviour tests for 19 ported ESG tools`）

### Task 4（若 Q2 裁「是」）: financials ×1

同 Task 2/3 機制：`market_data/company/financials.py` 新 `EXTRA_COMPANY_TOOLS`（1 entry，verbatim 自 ref financials.py）＋契約測試更新＋2 顆行為測試＋full gate＋commit。

### Task 5（若 Q3 裁「是」）: broker ×9

**Files:**
- Create: `bawan-mcp/bawan/market_data/market/broker.py`（新模組；`discover_tool_modules()` 自動掃描，無需改 registry）
- Create: `bawan-mcp/tests/contract/test_broker.py`

- [ ] Step 1: 契約測試先行（23→… 無；新模組 EXPECTED_TOOLS=9）
- [ ] Step 2: `BROKER_TOOLS` 9 個 ListToolSpec verbatim 自 `TWSEMCPServer/tools/broker.py:9-…`（formatter lambda 一併逐字複製）；`register_tools(mcp, client)` 用 `create_list_tool` 迴圈（KF-C `EXTRA_LIST_TOOLS` 模式）；SOURCE_TAGS 自動歸屬 twse —— 確認 `registry.py` 對新模組的 tag 推導正確
- [ ] Step 3: 行為測試套 KF-C4 模板：render＋empty＋filter（4 支有 `filter_field="券商名稱"` 者加 name-filter/no-match）＋≥3 pagination
- [ ] Step 4: gates（scoped pytest、lint-imports、full suite 0 failed）＋commit

### Task 6（可選）: integration smoke — t187ap46 drift

- [ ] Step 1: `tests/integration/` TWSE-openapi 家族加 19 端點 fetch_or_skip smoke（IF-B2 模式），確認 live 可達或記錄漂移
- [ ] Step 2: Commit

### Task 7: 收尾（檔案/ledger/收尾閘）

- [ ] Step 1: 修正 `bawan/FEATURE-MAP.md:161` 過時註記（9 家族實際狀態＋KF-D 結果；basic_info ×11 與 block_trades 維持既有裁示記錄）
- [ ] Step 2: `build_server()` zero-warning probe＋工具總數探測（ESG-only=201；+financials=202；+broker=211）
- [ ] Step 3: ledger 記錄（`2026-12-15-bawan-p4-ledger.md` 尾續 `## KF-D — …` 段：範圍裁示引用、commit hashes、gate 精確數字、`=== KF-D CLOSED ===`）＋任務報告（含全部 diff 輸出）
- [ ] Step 4: store：節點 confirm 記錄＋closeout note
- [ ] Step 5: Commit

## Self-Review 備註

- 41 支缺口全數有歸屬任務或既有裁示：ESG-19→Task 2/3；financials-1→Task 4（待裁）；broker-9→Task 5（待裁）；basic_info-11＋block_trades-1→既有排除裁示（Task 7 Step 1 記錄在案）；FEATURE-MAP 修正→Task 7。
- 無 global tool-count 測試（l7kg 證實），Task 7 Step 2 的探測補上可見性。

---

## KF-E — basic_info bundle（user ruling 2026-12-16：Q1 全補 / Q2 維持預設）

**裁示**：Q1 全補 —— SIMPLE_BASIC_INFO_TOOLS 淨新增 CompanyToolSpec 全數移植；Q2 get_block_trades_daily（/block/BFIAUU_d）維持 m10825「2」排除。

**範圍**：`TWSEMCPServer/tools/company/basic_info.py:102-129`（digest sha256:fbeadda89a54d8db1b17d871cf95dc06973373594a5e6a5f177860d9137b9bed，computeDigest 慣例：trimEnd/\n 串接/無尾換行，impl wagui packages/core/src/verify/digest.ts）13 entries；2 支 P3e 已移植（t187ap03_L get_company_profile、t187ap14_L get_company_eps_statistics）→ 淨剩 11，全為純 (endpoint, name, desc) 三元組（無 formatter/filter，KF-D ESG 同形）。

**執行中查證（ground truth，修正前段誤記）**：先前記錄聲稱 bundle 內 t187ap08_L 與 P3e get_market_disposal_stocks 同名衝突——經實查 ref 檔：**t187ap08_L 不在 102-129 bundle 內**（僅為 ref:147-155 自訂工具 get_company_board_insufficient_shares 的 endpoint，該工具早已移植、在 EXPECTED_TOOLS）；get_market_disposal_stocks 屬 SIMPLE_LIST_TOOLS（ref:51），與本 bundle 無涉。11 支淨新增名稱在 bawan 全庫 grep 計數全為 0——**零衝突、零 shadow、零預期 warning**。
- **決議（依 user ruling ×4：Q1 全補）**：11 entries 全數 verbatim 入 `EXTRA_COMPANY_TOOLS`；無任何排除；probe 閘標準維持 warnings=0；live 總數 211→222。

### Task 8: spec-first

- [x] Step 1: digest 計算完成（102-129）
- [x] Step 2: node `bawan.marketdata.company-basic-info-remainder-batch` → verify_citations 1/1 → confirmed（user ruling ×3 記錄為 review event，reviewer=sensei）

### Task 9: TDD port（mirror KF-D 317cac8/88af4e3）

**Files:**
- Modify: `bawan-mcp/bawan/market_data/company/basic_info.py` — 新 `EXTRA_COMPANY_TOOLS`（11 entries verbatim＋2 P3e 排除註解）＋ register_tools 尾端 `create_company_tool` 迴圈 ＋ docstring 更新
- Modify: `bawan-mcp/tests/contract/test_company_basic_info.py` — EXPECTED +N、bundle-shape/render/empty 測試、exact-count registration；移除 conflict-#1「unported」註記

- [x] Step 1: RED — 契約測試 asserted 11 新 entries（live 新 names +11，EXPECTED_TOOLS 25→36）
- [x] Step 2: GREEN — verbatim port＋註冊迴圈
- [x] Step 3: fidelity diff（contract recipe vs ref:102-129，ignoring import lines）→ 0 ">" lines
- [x] Step 4: gates — scoped pytest、contract-file gate、default suite 0 failed、build_server() probe warnings=0 且總數 222、lint-imports、ruff changed paths only
- [x] Step 5: commit

### Task 10: 收尾

- [x] Step 1: FEATURE-MAP.md:169 更新（殘留缺口 12 → 1：僅 get_block_trades_daily 維持排除）
- [x] Step 2: ledger 續 `## KF-E` 段＋`=== KF-E CLOSED ===`
- [x] Step 3: 報告 `bawan-mcp/bawan/followup-ksection-report-E.md`（含全部 diff）
- [x] Step 4: store node confirm＋closeout note
- [x] Step 5: commit