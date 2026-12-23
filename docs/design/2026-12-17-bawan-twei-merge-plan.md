# bawan ← twei 合併計劃（K 段後續：總經／金融統計網域）

日期：2026-12-17　狀態：待人工確認（spec gate）
使用者決定（m14535）：①命名方案 B＋泛用名加 `twei_` 中綴　②落點 `bawan/macro/`　③twei repo 凍存歸檔　④合併後重新 sync 驗證行為。

## 0. 背景與範圍

twei（獨立 repo，凍存於 commit 031701e，109 tests green）是臺灣總經／金融統計 MCP server：
7 官方來源（CBC 央行 API、NDC 國發會、主計處、金管會、財政部、集保、期交所/上市上櫃統計）
→ 本地 SQLite 快取（twei.db，580MB，不入 git）→ 15 支 MCP tool（7 查詢＋8 分析）。

合併目標：把 twei 移植為 `bawan/macro/` 頂層網域套件，工具計數 222 → 237；
零新依賴（httpx/pandas/mcp 皆既有）；twei 的 specs/、facts/、runs/ 保留於凍存 repo 作為歷史。

## 1. 命名映射（決定①：B 方案；泛用／易撞名加 twei_ 中綴）

撞名分析（vs bawan 222 支，/tmp 精確比對）：exact collision 0；
語義近鄰：`compare`（portfolio_compare_tickers、backtesting_compare_strategies）、
`business_cycle`（get_business_cycle_indicators）、`market_valuation`（get_otc_valuation、
get_stock_valuation_ratios）、`market_sentiment`（research_analyze_sentiment）、
`get_series`（bawan 價格序列家族易混淆）。

| # | 原 twei 名 | 新 bawan 名 | 理由 |
|---|-----------|------------|------|
| 1 | sync | **bawan_twei_sync** | 泛用動詞（使用者指定） |
| 2 | sync_status | **bawan_twei_sync_status** | 泛用（使用者指定） |
| 3 | derive | **bawan_twei_derive** | 泛用（使用者指定） |
| 4 | latest | **bawan_twei_latest** | 泛用動詞 |
| 5 | compare | **bawan_twei_compare** | 泛用＋近鄰 2 支 compare_* |
| 6 | get_series | **bawan_twei_get_series** | 與 bawan 價格序列家族混淆風險 |
| 7 | business_cycle | **bawan_twei_business_cycle** | 與 get_business_cycle_indicators 語義近鄰（NDC 燈號重疊） |
| 8 | market_valuation | **bawan_twei_market_valuation** | valuation 家族拥挤（2 支近鄰） |
| 9 | market_sentiment | **bawan_twei_market_sentiment** | sentiment 家族（research_analyze_sentiment） |
| 10 | search_indicators | bawan_search_indicators | 名字特有（indicator catalog） |
| 11 | describe_indicator | bawan_describe_indicator | 名字特有 |
| 12 | export_momentum | bawan_export_momentum | 名字特有 |
| 13 | term_structure | bawan_term_structure | 名字特有 |
| 14 | credit_conditions | bawan_credit_conditions | 名字特有 |
| 15 | global_environment | bawan_global_environment | 名字特有 |

規則：`bawan_` 前綴一律；原本較泛用或可能與現有 222 支撞名／混淆者，中綴 `twei_`。
docstring 須註明與 get_business_cycle_indicators（NDC 單源燈號）的分工：
bawan_twei_business_cycle 是 7 源儀表板（含 CBC 利率、GNP、物價、就業…），後者是 NDC 原始欄位查詢。

## 2. 落點與架構（決定②）

```
bawan/macro/                  # 新頂層網域（discover_tool_modules 自動發現）
├── __init__.py               # register_tools(registrar, client) 入口
├── db.py                     # ← twei/twei/db.py（SQLite 三層：raw/indicators/obs）
├── queries.py                # ← twei/twei/queries.py
├── analytics.py              # ← twei/twei/analytics.py（888 行，8 分析）
├── normalize.py              # ← twei/twei/normalize.py
├── sync.py                   # ← twei/twei/sync.py（7 源同步；CBC verify=False 特例保留＋註解）
├── parsers/                  # ← twei/twei/parsers/（cbc/securities/ndc/wide/customs/bot/mol/stocks/common）
└── tools.py                  # 新寫：15 支 fastmcp 工具（ToolRegistrar＋新命名）
```

- server 層改寫：twei 用舊版 `mcp.server.mcpserver.MCPServer`；bawan 用 fastmcp 4.1.3＋
  `ToolRegistrar`（@mcp.tool＋@handle_api_errors 風格，參照 bawan/market_data/company/esg.py）。
  邏輯層（db/queries/analytics/sync/normalize/parsers）框架無關，原樣移植（僅改 import 前綴）。
- DB 路徑：不再硬編碼 repo 內 twei.db；改 env `BAWAN_MACRO_DB`（預設 bawan 資料目錄下 macro.db）。
- sync 入口：`python -m bawan.macro.sync`（或 pyproject script `bawan-macro-sync`）。
- Python：twei 要求 ≥3.14，實測 3.13.14 compileall 全過；移植後以 bawan venv（3.13）測試為準。
- 與 `bawan/market_data/macro/`（NDC 燈號＋匯率薄 wrapper）的分工寫入兩套 docstring 與 skills。

## 3. Tasks

### Task 1 — Spec gate（本文件＋store 節點）
- [x] 撞名分析（exact 0／近鄰 5，見 §1）
- [x] 計劃書（本文件）
- [ ] store 節點 9 支（bawan.macro.twei-merge.*）：query-tools-batch、analytics-tools-batch、
      storage-sync、parsers、naming-constraint、cbc-cert-constraint、
      signal-governance-constraint、docs-merge、repo-freeze
- [ ] verify_citations 全綠 → 人工確認 gate（sensei）

### Task 2 — 核心移植（邏輯層原樣）
- [ ] bawan/macro/{db,queries,analytics,normalize,sync}.py＋parsers/ 移植（import 改 bawan.macro.*）
- [ ] CBC verify=False 特例保留並加來源註解（cpx.cbc.gov.tw 憑證鏈，twei constraint.cbc.cert-chain）
- [ ] 3.13 相容確認（bawan venv compileall＋import smoke）
- [ ] 零新依賴確認（pyproject 不動 dependencies）

### Task 3 — Server 層改寫（15 支 fastmcp 工具）
- [ ] tools.py：15 支工具按 §1 命名註冊（ToolRegistrar；@handle_api_errors）
- [ ] DB 路徑 env 化（BAWAN_MACRO_DB）；sync CLI 入口
- [ ] 注册驗證：build_server() 237 支、zero-warning probe

### Task 4 — 測試移植
- [ ] twei 109 tests 移植：parsers fixtures、normalize、sync replay、db、analytics（原樣）
- [ ] test_server.py 改寫為 fastmcp smoke（工具存在性＋命名＋schema）
- [ ] 契約檔 gate＋預設全套件綠

### Task 5 — 重新 sync＋等價驗證（決定④）
- [ ] 空 DB 全新 sync 7 來源（live）
- [ ] 與凍存 twei.db 抽樣比對：sync_status 列數、business_cycle／market_valuation／
      term_structure／credit_conditions 关键數值一致（或差異可解釋＝來源更新）
- [ ] 15 支工具 live smoke（各呼叫一次，結構正確）

### Task 6 — 文件／skills 合併（決定③連動）
- [ ] README.md：資料來源＋7 官方統計源、安裝章節加 macro sync、工具計數 222→237、
      版權章節加 twei attribution（MIT © 2026 Nowng，凍存於 stock/twei）
- [ ] skills/bawan-mcp.md：新增分類「總經／金融統計（macro）」15 支工具＋參數＋範例；索引計數更新
- [ ] 新 skills/bawan-macro-analysis.md：改编自 twei/skills/taiwan-macro-analysis.md
      （分析紀律＋七步流程＋報告模板），工具名換 §1 新名；與 bawan-market-overview.md
      cross-ref 分工（macro＝總經位置；market-overview＝大盤技術/籌碼）
- [ ] skills/bawan-market-overview.md：Step 7 總經事件段引用 macro 工具
- [ ] twei/skills/*.md 不搬入 bawan-mcp（隨 repo 凍存）

### Task 7 — Gates＋收尾
- [ ] 預設全套件＋contract gate＋lint-imports＋ruff（僅changed paths）＋coverage report
- [ ] twei repo 凍存：git tag archive/frozen-031701e＋README 頂部歸檔註記（唯讀）
- [ ] ledger（stock/../../../docs/design/2026-12-17-bawan-twei-merge-ledger.md）＋
      report（bawan-mcp/bawan/followup-twei-merge-report.md）＋conventional commits

## 4. 風險與對策

1. fastmcp 改寫簽型轉換（list[dict]／dict|None／Annotated 驗證）→ Task 3 smoke＋schema 測試把關。
2. NDC 燈號雙軌混淆 → §1 分工註解＋skills 指引（何时用哪支）。
3. 580MB DB 不入 git → Task 5 全新 sync＋等價比對；fixtures 測試不依賴 live DB。
4. 3.14→3.13 語意差異 → compileall 已過；Task 4 全測試以 3.13 venv 執行。
5. CBC 憑證鏈 workaround 資安註記 → constraint 節點＋程式碼註解保留（不擴散到其它來源）。

## 5. 不做（排除項）

- 不合併 twei 的 spike/（探查用一次性程式，隨 repo 凍存）。
- 不把 twei specs/ 節點搬入 stock store  originals（保留凍存 repo 作為歷史；
  stock store 只新建 bawan.macro.twei-merge.* 9 節點描述合併後行為）。
- 不改既有 222 支工具任何命名／行為。