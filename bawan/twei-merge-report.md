# twei merge report — 總經子系統移植為 `bawan/macro`（222 → 237 tools）

Date: 2026-12-17. Task: merge twei（同作者 MIT 總經 MCP server）into bawan。
Executor: orchestrator inline (native, sole writer).
User rulings: 評估報告後四項裁示（2026-12-17）＝ ①命名（初版 m14535：方案 B 加 `twei_` 防撞名；
**修訂 m15163：全部 15 支統一 `macro_` 字首**，實測 237 支 0 撞名）②落點 `bawan/macro/` ③twei repo 凍存歸檔 ④合併後重新 sync 兼作行為驗證。
放行：「1. 確認。開始往下進行」。
Spec nodes（stock store，9 支 `bawan.macro.twei-merge.*`：naming-constraint、storage-sync、
parsers、query-tools-batch、analytics-tools-batch、cbc-cert-constraint、signal-governance-constraint、
docs-merge、repo-freeze）：citations passRate 1.0，全部 confirmed by sensei。

## 1. 移植範圍與命名

twei 15 支 MCP tool → `bawan/macro/tools.py`（fastmcp 4.1.3 + ToolRegistrar 註冊，
`discover_tool_modules()` 自動發現，registry 零修改）。核心堆疊原樣移植（pure sqlite3＋pandas，
框架無關）：`bawan/macro/{db,queries,analytics,normalize,sync,parsers}.py`。

命名（裁示①，修訂 m15163）— 全部 15 支統一 `macro_` 字首（實測與原 222 支 0 撞名；原 `bawan_twei_`／`bawan_` 案已撤）：

| twei 原名 | bawan 新名 | | twei 原名 | bawan 新名 |
|---|---|---|---|---|
| sync | `macro_sync` | | business_cycle | `macro_business_cycle` |
| sync_status | `macro_sync_status` | | export_momentum | `macro_export_momentum` |
| get_series | `macro_get_series` | | term_structure | `macro_term_structure` |
| compare | `macro_compare` | | credit_conditions | `macro_credit_conditions` |
| latest | `macro_latest` | | market_valuation | `macro_market_valuation` |
| derive | `macro_derive` | | market_sentiment | `macro_market_sentiment` |
| search_indicators | `macro_search_indicators` | | global_environment | `macro_global_environment` |
| describe_indicator | `macro_describe_indicator` | | | |

衝突檢查：與原 222 支 0 exact-name collision；語義重疊 3 處均互補（NDC 燈號雙軌、整體 vs 個股估值、
大盤 vs 個股情緒），skill 檔案已交叉引用指引（見 §4）。

## 2. 行為等價驗證（裁示④：重新 sync）

全新 DB（`BAWAN_MACRO_DB=/tmp/macro-merge-test.db`）重新同步 7 源，與凍存 `../twei/twei.db` 比對：

- **7 源全 ok**：cbc 3,383,693／securities 3,440／ndc 18,292／mol 247／bot 72／customs 1,078／stocks 36 rows。
- **等價全等**：各源 indicator/obs counts delta=0（indicator 200/8/34/19/18/7/12）；樣本觀測同值
  （EG43M01=2.01@2026-10-01、BP01D01=25853.0@2026-11-30、EF03M01=26.56@2026-10-01）；
  ndc latest 3 列全同；cbc 2024 聚合 digest（85054 列, sum 63743769524.4368）全等。
- **15/15 tools live smoke OK**（build_server()+call_tool 實打）：7 支儀錶板全回預期旗標
  （business_cycle phase=expansion、credit_expanding、listed:valuation_expensive ERP pct 0.0、
  margin_expanding/cash_inflow、rate_gap_widening…），查詢 7 支（FTS 搜尋、describe、序列、比較、latest）
  與 derive（op=spread）正常。
- **CBC cert-chain constraint 保留**（spec：cbc-cert-constraint）：央行憑證鏈驗證行為原樣移植。

## 3. 測試與 gates

- 移植 twei 測試 105 支（fixtures replay，不依賴 live DB）＋新寫 fastmcp 註冊契約 18 支
  （15 支引數化名稱/描述驗證＋3 支 registrar 整合）＝ **tests/macro 123 passed**。
- 預設 suite（offline＋contract）全綠（見 ledger 當日記錄；本次 docs-only 變更後再跑確認，結果記於 ledger）。
- import-linter 8 條契約 kept / 0 broken（`bawan.macro` 納入分層）；ruff changed 路徑全過。
- Python 3.13.14 實測 compileall＋全 suite 透過（twei 原宣告 ≥3.14，移植時對齊 bawan ≥3.12）。
- 已知 cosmetic：sync 回傳 dict 與 `list[dict]` 型別註解不一致的 pydantic UserWarning（不影響行為，
  列為未來 erratum 候選，未裁示不改）。

## 4. 檔案合併（spec：docs-merge）

- `README.md`：工具計數 222→237、功能域表加 `macro`、分類總覽加總經列、資料來源表加 5 個新源
  （securities/mol/bot/customs/stocks）＋cbc/ndc 描述擴充、環境變數加 `BAWAN_MACRO_DB`、
  故障排除加快取同步列、階段史加 twei 合併、版權章加 twei attribution。
- `skills/bawan-mcp.md`：新增 **§14 總經資料（twei 合併快取）（15 支）**完整工具型錄（引數＋範例）、
  索引表第 14 列、playbooks 清單、日期慣例例外（macro 用 `YYYY-MM-DD`）。
- `skills/bawan-macro-analysis.md`（新）：自 twei playbook 移植，工具名全換新字首、
  加「資料前提」（sync_status 查 freshness）與 cross-ref 分工（本 playbook 管總經位置、
  bawan-market-overview 管大盤技術/籌碼）。
- `skills/bawan-market-overview.md` Step 7：加 3 支 macro 儀錶板工具＋指引「完整總經脈絡改用
  bawan-macro-analysis.md 七步框架」。
- 雙軌指引（NDC 燈號）：`get_business_cycle_indicators`（即時 API 版）與 `macro_business_cycle`
  （本地快取儀錶板版）互存；檔案明示日常分析以 macro 版為準、交叉驗證用 API 版。

## 5. twei repo 凍存（spec：repo-freeze）

原 repo（`stock/twei/`）加凍存宣告後保留 git history 歸檔；程式碼以 copy＋attribution 進入
`bawan/macro`（上游著作權宣告見 README §6）。凍存後不再維護，後續總經演化只在 bawan 進行。

## 6. Commits（bawan-mcp）

| commit | 內容 |
|---|---|
| `8814c48` | feat(macro): port twei core stack into bawan.macro (db/queries/analytics/normalize/sync/parsers) |
| `4f4a4fb` | feat(macro): register 15 bawan_twei/bawan macro tools via ToolRegistrar |
| `d28e8f3` | test(macro): port twei test suite (105) + fastmcp registration contract (18) |
| `17748ec` | chore(skills): typo fixes |
| `378245b` | docs: README 237 tools, bawan-mcp.md §14, bawan-macro-analysis playbook, market-overview cross-refs |

## 7. 殘留與後續

- `BAWAN_MACRO_DB` 未設定時預設 `<bawan-mcp 根>/macro.db`；正式使用請先 `macro_sync` 初始化
  （或 `uv run python -m bawan.macro.sync`）。580MB 快取不入 git（gitignore 已含）。
- pydantic UserWarning（sync 回傳型別註解）未修（零行為變更原則，待裁示）。
- 凍存 repo 內的舊 skills/twei.md、taiwan-macro-analysis.md 隨 repo 歸檔，不再更新。