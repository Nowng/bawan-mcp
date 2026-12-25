# bawan MCP Server

[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![MCP](https://img.shields.io/badge/MCP-Compatible-green.svg)](https://modelcontextprotocol.io/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**bawan** 是一個面向臺灣證券市場（上市、上櫃、期貨、總體）的 [Model Context Protocol](https://modelcontextprotocol.io/)（MCP）伺服器，讓 AI agent 能直接查詢公開市場資料：即時與歷史行情、公司基本面、ESG、三大法人籌碼、期權部位、技術指標、ETF、個股揭露、總體經濟與研究分析。

全部工具皆為**唯讀**（標註 `readOnlyHint`／`idempotentHint`），不修改任何上游資料；伺服器另掛載 `/health` 端點（不回呼上游，供容器健康檢查）。

本專案以**規格驅動（spec-driven）**方式開發：自兩個 MIT 授權上游專案（[TWSEMCPServer](https://github.com/twjackysu/TWStockMCPServer)、[maverick-mcp](https://github.com/wshobson/maverick-mcp)）以 wagui 規格 store 提取、確認規格後逐階段移植，並透過契約測試與雜湊驗證保持與參照行為等價（詳見 [§5 開發過程](#5-開發過程簡述wagui-規格驅動)）。

- 版本：1.0.0｜執行環境：Python ≥ 3.12｜框架：FastMCP 4.1.3
- 規模：**278 個 MCP 工具**、**13 個 prompt 範本**（9 個工具使用範本＋4 個工作流程 prompt；其中 `run_backtest_workflow`、`run_research_loop` 需 `[backtesting]` 選裝，未安裝時為 11 個）
- 傳輸：stdio（預設）或 streamable HTTP（預設 `127.0.0.1:8003`，路徑 `/mcp`）

## 目錄

1. [專案目標與功能簡述](#1-專案目標與功能簡述)
2. [支援的 Agent 平臺](#2-支援的-agent-平臺)
3. [安裝說明](#3-安裝說明)
4. [MCP 工具簡介](#4-mcp-工具簡介)
5. [開發過程簡述（wagui 規格驅動）](#5-開發過程簡述wagui-規格驅動)
6. [版權與授權](#6-版權與授權)

---

## 1. 專案目標與功能簡述

### 目標

讓任何 MCP 相容的 AI agent（Claude Code、Cursor、VS Code Copilot、Gemini CLI 等）以自然語言查詢與分析臺灣金融市場，資料全部來自政府與公開資訊來源（見 §4 資料來源表），不需要付費行情授權。

### 功能域（domain package 架構）

| 領域套件 | 內容 |
|---|---|
| `market_data` | 上市/上櫃行情、歷史價格、公司資料、ESG、財務、MOPS 揭露、ETF、總經、權證、即時報價 |
| `chips` | 三大法人買賣超、融資融券、當沖、集保股權分散、內部人持股 |
| `derivatives` | 期交所期貨/選擇權：行情、部位、Put/Call Ratio、保證金；選擇權 IV/Greeks（Black-76） |
| `technical` | 技術指標（MA、KD、RSI、MACD、布林通道等，由還原權息價格序列計算） |
| `screening` | 價值/成長選股、同業比較 |
| `research` | 深度研究（deep research）agent：新聞／sentiment 聚合分析，需選裝 extra |
| `research_loop` | RD-Agent 式研究迴圈：實驗 ledger 登記／狀態推進／發現記錄（本地 SQLite，4 支工具）；策略假說→回測／factor 評估→發現的封閉迴圈 |
| `backtest` | 回測引擎與策略（含 HTML 圖表報告、訊號表匯出；需選裝 extra） |
| `portfolio` | 自選股、交易日誌、風險分析 |
| `macro` | 總經資料（twei 合併）：7 官方來源本地 SQLite 快取（央行/國發會/內政部/關稅署…），景氣儀錶板、出口動能、利率曲線、信用條件、市場估值/情緒、總經查詢（15 支工具） |
| `analyst` | 法人預估共識：分析師目標價、評等分佈、分期 EPS 預估（Yahoo Finance 第三方彙總，僅供參考；1 支工具） |
| `platform` | 伺服器組裝、HTTP 使用者端、快取、分頁、錯誤處理、registry |

### 設計原則

- **唯讀、冪等**：所有工具標註 MCP `ToolAnnotations`（read-only / non-destructive / idempotent / open-world），client 可安全平行呼叫。
- **分層契約**：以 import-linter 強制領域分層（forward-only layers、領域間 forbidden imports），13 條契約全綠。
- **可選依賴降級**：`research`／`backtesting` 為選裝 extra；未安裝時對應工具以「零註冊＋一行 warning」降級，不影響其餘 200+ 工具。
- **錯誤中文化**：引數錯誤回覆中文提示（沿自上游行為契約）。

---

## 2. 支援的 Agent 平臺

bawan 是標準 MCP 伺服器，**任何實作 MCP 的 client 皆可連線**。提供兩種 transport：

### 方式 A：stdio（預設，本機程式）

於 client 的 MCP 設定加入（`mcpServers` 格式，適用 Claude Desktop、Cursor、Windsurf、Gemini CLI、Cline 等）：

```json
{
  "mcpServers": {
    "bawan": {
      "command": "uv",
      "args": ["run", "--directory", "/absolute/path/to/bawan-mcp", "python", "-m", "bawan.platform.app"]
    }
  }
}
```

Claude Code 亦可一行加入：

```bash
claude mcp add bawan -- uv run --directory /absolute/path/to/bawan-mcp python -m bawan.platform.app
```

### 方式 B：streamable HTTP（常駐服務）

```bash
uv run python -m bawan.platform.app --transport http --host 127.0.0.1 --port 8003
```

client 設定指向 `http://127.0.0.1:8003/mcp`；健康檢查：`curl http://127.0.0.1:8003/health` 應回 `ok`。

> 上游專案的公開示範（VS Code Copilot、Gemini CLI）同樣適用：只要 client 支援 MCP 的 tools/prompts 即可。

### 附隨 skills（agent playbooks）

倉庫 `skills/` 附 8 份 playbook，讀者為小型語言模型：`bawan-mcp.md`（唯一工具介面型錄）＋7 份分析工作流程（個股技術面、大盤、總經、基本面、選擇權、市場情緒、研究迴圈）。接 LLM agent 時建議將 `bawan-mcp.md` 載入 system prompt，並依任務型別載入對應 playbook；研究迴圈流程見 `bawan-research-loop.md`（假說登記→回測→factor 評估→發現記錄）。

---

## 3. 安裝說明

### 需求

- Python ≥ 3.12
- [uv](https://docs.astral.sh/uv/)（建議；倉庫附 `uv.lock` 鎖定依賴）或一般 pip

### 自動安裝（uv，建議）

```bash
git clone <repo-url> bawan-mcp
cd bawan-mcp
uv sync                      # 自動建立 .venv 並安裝全部依賴
# 選裝領域（依需要）：
uv sync --extra research     # 研究 agent（langchain/langgraph）
uv sync --extra backtesting  # 回測（vectorbt/scikit-learn/jinja2 報告；plotly 經 vectorbt 引入）
uv sync --extra dev          # 開發工具（pytest/ruff/import-linter）
```

### 手動安裝（pip）

```bash
git clone <repo-url> bawan-mcp
cd bawan-mcp
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"                     # 核心＋開發工具
# 或加選領域： pip install -e ".[dev,research,backtesting]"
```

### 啟動與驗證

```bash
# stdio（供 MCP client 連線；本機直接執行時常駐等待 stdin）
uv run python -m bawan.platform.app

# HTTP 模式＋健康檢查
uv run python -m bawan.platform.app --transport http --port 8003 &
curl http://127.0.0.1:8003/health        # → ok

# 工具註冊探針（應列出 278 tools，無 warning）
uv run python -c "from bawan.platform.server import build_server; \
m = build_server(); print('ok', m.name)"
```

### 環境變數（全部選填）

| 變數 | 用途 | 未設定時 |
|---|---|---|
| `FINMIND_API_TOKEN` | FinMind 財報/新聞資料通道（research 工具） | FinMind 通道自動不掛載（正常降級；Anue 新聞通道仍可用） |
| `SEARXNG_BASE_URL` | 自架 SearXNG 例項（JSON 格式）位址 | SearXNG 通道自動不掛載 |
| `BAWAN_MACRO_DB` | 總經快取 SQLite 路徑（§4 macro 分類） | 預設 `<bawan-mcp 根>/macro.db` |

專案目錄下的 `.env` 檔會自動載入（不覆寫既有環境變數）。

### 故障排除

| 症狀 | 原因 | 解法 |
|---|---|---|
| 啟動即 SyntaxError/依賴安裝失敗 | Python < 3.12 | 改用 Python 3.12+（`uv python install 3.12`） |
| `research_*`／backtest 工具不出現 | 對應 extra 未安裝（零註冊＋warning log 為設計行為） | `uv sync --extra research` / `--extra backtesting` |
| 部分工具回上游錯誤 | 資料來源無法連線或被 WAF 限流（如期交所偶發 403，約數十分鐘冷卻） | 稍後重試；`/health` 不受影響（不回呼上游） |
| research 報告缺少財源引用 | 未設 `FINMIND_API_TOKEN` | 設定 token（見上表）；Anue 通道仍提供新聞面 |
| HTTP 模式啟動失敗 `Address already in use` | 埠號被佔用 | 換 `--port`，或先終止舊程式 |
| 開發時 `lint-imports: command not found` | 未安裝 dev extra 或未經 `uv run` | `uv sync --extra dev` 並用 `uv run lint-imports` |
| 測試失敗疑似環境問題 | 預設 suite 已排除 live API 測試 | 本機驗證：`uv run pytest`（約 3000 項）；live 驗證：`uv run pytest -m integration tests/integration`（需網路，可加 `FINMIND_API_TOKEN`） |
| macro 工具回傳空資料（rows=0） | 總經本地快取尚未同步 | 呼叫 `macro_sync`（或 `uv run python -m bawan.macro.sync`）同步 7 官方來源；freshness 用 `macro_sync_status` 確認 |

---

## 4. MCP 工具簡介

### 分類總覽（267 個工具）

| 分類 | 數量 | 內容與示例提問 |
|---|---|---|
| **市場資料** `market_data` | 148 | 上市/上櫃日收盤與歷史行情、個股日K/月K/年K、估值、融資融券、當沖統計、除權息、公司基本資料與董監、ESG、財務報表（MOPS 綜合損益/資產負債/現金流量）、月營收、股利分派、重大訊息、法說會、ETF（基本資料/月統計/成分股/淨值折溢價）、類股指數、權證、總體（景氣燈號、PMI、匯率）、盤中即時報價、**交易標的清單**（`market_data_list_symbols`：上市/上櫃可交易程式碼）、**交易日感知價格歷史快取**（`market_data_get_price_history`/`_batch`：以 TWSE 交易日曆為基準、CAS 併發安全、SQLite 本地快取）、**本益比河流圖**（`market_data_get_pe_river_chart`：歷史 EPS 季度帶＋分位 PER 帶位）、**財報健檢評分**（`market_data_get_company_health_check`：多構面財報健康檢查）。*"分析臺積電最近走勢" / "鴻海近五年配息穩定嗎？" / "0050 現在溢價多少？"* |
| **投資組合** `portfolio` | 31 | 自選股管理、交易日誌、風險分析、**價格警示**（`portfolio_price_alert_add`/`_remove`/`_list`＋`price_alert_check`：五類 condition_type、持倉＋自選股 universe、scheduler 共享單例掃描）、**組合最佳化**（選裝 extra `[portfolio-opt]`：`portfolio_optimize` — PyPortfolioOpt 最大 Sharif/最小波動/前沿/階層風險parity HRPOpt）、**風險持久化**（快照儲存、警報歷史、確認機制）、**風險指標**（Historical VaR、Beta 暴露度）。*"把我的持倉加進自選股" / "這五檔怎麼配權重最優？" / "計算組合的 Historical VaR"* |
| **期貨與選擇權** `derivatives` | 22 | 期交所期貨/選擇權每日行情、三大法人期權部位、大額交易人未沖銷部位、Put/Call Ratio、保證金統計；可回溯查詢；**選擇權 IV/Greeks**（Black-76 純 numpy pricer、無 scipy：`options_implied_volatility` 反解隱含波動率／`options_greeks` delta·gamma·vega·theta／`options_iv_surface` 單日全履約價 IV 曲面／`options_iv_surface_live` live-fetch 自動抓價）、**組合到期損益** `options_compute_payoffs`（Black-76 純 numpy：履約價損益表/最大回撤/損益兩平）。*"臺指期籌碼現在偏多還是偏空？" / "這口 TXO 選擇權的隱含波動率和 delta 多少？"* |
| **籌碼面** `chips` | 12 | 上市/上櫃三大法人買賣超、融資融券、當沖、集保股權分散（大戶/散戶持股比例）、內部人持股異動。*"外資今天買超哪些股票？"* |
| **選股** `screening` | 9 | 價值型/成長型篩選、同業比較、**開放條件選股** `screening_run_custom`（20 欄目錄×六運運算元×all/any 組合）。*"幫我找被低估的價值股"* |
| **技術分析** `technical` | 10 | 還原權息日K、MA、KD、RSI、MACD、布林通道等指標計算；**TA-Lib 指標引擎**（選裝 extra `[indicators]`：`technical_indicator_info` 目錄＋`technical_compute_indicator` 40 個策展函式）；**多時間框架聚合** `technical_resample`（日→週/月 OHLCV 聚合，白名單 freq）、**K線型態偵測** `technical_detect_patterns`。*"鴻海的月K線走勢"* |
| **回測** `backtest`（選裝 extra） | 15 | vectorbt 回測引擎、ML 策略、walk-forward 分析、**HTML 圖表報告**（`backtesting_generate_report`）、**訊號表匯出**（`backtesting_export_signals`，供 factor 工具橋接）、**選股×回測橋接**（`backtesting_from_screener`：選股結果直接進回測）。*"用動能策略回測臺積電過去三年"* |
| **因子分析** `factor` | 3 | 因子 IC（逐日截面 Spearman、ICIR／t-stat）、分數量化前視報酬（spread）、turnover（rank 自相關）；alphalens-reloaded 方法論逆向、零執行期依賴。*"這個因子的 IC 穩定嗎？" / "分數前 20% 的報酬 Spread 多少？"* |
| **排程** `scheduler`（選裝 extra） | 4 | 行程內 cron 排程（APScheduler BackgroundScheduler）：`scheduler_add_job`／`scheduler_list_jobs`／`scheduler_remove_job`／`scheduler_run_now`；job registry（name→cron/task/args/status/last_error）、in-memory 為準。*"幫我掛一個每天凌晨兩點執行的排程" / "家中有沒有排程 job？"* |
| **研究** `research`（選裝 extra） | 3 | `research_run_comprehensive`、`research_analyze_company`、`research_analyze_sentiment`：多來源新聞／sentiment 聚合的 deep research 報告。*"幫我製作一份臺積電的全面研究報告"* |
| **研究迴圈** `research_loop` | 4 | `research_loop_` 字首：實驗 ledger（create/list/update/record_finding；sha256 簽名 dedup、寫入本地 bawan.db）——RD-Agent 式研究迴圈的登記基礎設施。*"把這個假說登記進研究 ledger"* |
| **總經** `macro`（twei 合併） | 15 | 7 官方來源本地 SQLite 快取：景氣迴圈/出口動能/利率曲線/信用條件/市場估值/大盤情緒/國際環境儀錶板＋總經序列查詢（FTS 搜尋、多序列比較、自訂派生計算）。*"現在處於景氣迴圈哪個階段？" / "出口年增率最近轉正了嗎？"* |
| **盤後日報** `briefing` | 1 | `post_market_briefing`：盤後自動彙整大盤指數、加權成交值、三大法人、波段提醒與自選股動態的日報。*"今天盤後表現如何？"* |
| **法人預估** `analyst` | 1 | `get_analyst_consensus`：分析師共識目標價（平均/中位數/最高/最低）、評等分佈、分期 EPS 預估——Yahoo Finance 第三方彙總（非官方交換資料），輸出恆附來源標註與查詢時間。*"法人對臺積電的目標價估多少？"* |

### 資料來源

| 來源代號 | 機構 | 內容 |
|---|---|---|
| `twse` | 臺灣證券交易所 | OpenAPI＋網頁 API＋MIS 即時報價：公司治理、ESG、財務、行情、估值、法人、權證等 |
| `tpex` | 櫃買中心 | 上櫃行情、三大法人、融資融券、注意/處置股、指數、零股 |
| `taifex` | 臺灣期貨交易所 | 期權行情、部位、P/C Ratio、保證金 |
| `mops` | 公開資訊觀測站 | 財報、月營收、股利、重大訊息、董監持股、庫藏股、法說會 |
| `tdcc` | 集保結算所 | 集保戶股權分散表 |
| `sitca` | 投信投顧公會 | ETF 基本資料與月統計 |
| `ndc` | 國家發展委員會 | 景氣對策訊號、景氣指標、PMI/NMI；另以 ZIP 內 CSV 同步燈號/指標歷史至 macro 快取 |
| `cbc` | 中央銀行 | 每日匯率；另以查詢作業網路 API 同步金融統計（~338 萬筆，1960 起）至 macro 快取 |
| `securities` | 央行經研處 | 「證券劃撥存款」月報（macro 快取） |
| `mol` | 內政部 | 各項統計（戶口、移民、物價、就業、薪資；macro 快取，data.gov.tw） |
| `bot` | 央行外匯/利率類統計 | data.gov.tw JSON（macro 快取，滾動 ~3 年） |
| `customs` | 財政部關稅署 | 進出口統計（macro 快取，2014 起） |
| `stocks` | 上市/上櫃公司 | 每月自結盈餘（macro 快取，data.gov.tw） |
| `yahoo` | Yahoo Finance（奇摩股市） | 法人預估共識：分析師目標價、評等分佈、分期 EPS（第三方彙總，非官方交換資料；bawan.analyst） |
| （研究通道） | Anue/中時、FinMind、SearXNG | 新聞搜尋與情緒分析來源；FinMind 需 token、SearXNG 需自架 |

各資料之使用受其機構之開放資料/服務條款規範。

---

## 5. 開發過程簡述（wagui 規格驅動）

bawan 不是手寫的重複實作，而是以 wagui spec store 為核心的**逆向移植管線**：先從兩個上游倉庫提取「事實」，生成規格節點，經人工確認後才允許實作，實作再以測試與雜湊驗證對齊參照。流程如下：

### 管線六步驟

1. **掃描（scan）**：以 tree-sitter 解析上游與目標倉庫，抽取函式/工具註冊等「事實」（facts.json）。
2. **規格提取（mine）**：由事實生成 EARS 格式的需求節點（event-when-system-then 語法）；每個節點**必須引用來源**：檔案路徑＋行號範圍＋內容 sha256 digest，無效引用將被驗證程式 reject。
3. **人工確認門（confirm gate）**：規格節點經引用驗證（citations pass）後進入 review queue，由維護者逐項 confirm/reject；reject 的回到 rework pool。目前 store 共 791 個節點（556 requirement＋6 design-decision＋229 impl-note），全部 confirmed（含 P1/P2 roadmap 新增的 16 個節點：8 requirement＋8 impl-note；法人預估共識 6 個 under_review nodes 業經維護者 confirm）。
4. **實作（implement）**：每個實作階段先寫 plan（任務分解）→ TDD（先紅後綠的契約測試）→ 移植；對「簡單工具」以工廠 spec 宣告式註冊，保持與上游逐字等價。
5. **gates 驗證**：預設測試 suite（約 3700 項，排除 live API）、integration live sweep（實際介接上游 API，最近一次 213/213 全綠）、import-linter 分層契約（13 kept / 0 broken）、ruff lint（僅 changed 路徑）。
6. **ledger 與報告**：每個階段的決策、偏離（deviation）與裁示（ruling）記錄於 ledger；完成後產出 verification report 與 FEATURE-MAP 更新，並以 conventional commit 入庫。

### 階段史

P1 平臺骨架 → P2 市場資料/籌碼/衍生性 → P3 平臺擴充（工廠、快取、DB）→ P4 研究/評測 → P4e 契約移植 → K-section 追補（對照上游工具清單逐批補齊；上游 177 個工具中已覆蓋 176，唯一未做者為經裁示排除的 `get_block_trades_daily`）→ twei 總經合併（同作者 MIT 專案 twei 的 15 支總經工具與同步堆疊移植為 `bawan/macro`，live 同步等價比對後凍存歸檔 twei repo）→ parallel-rtk 整合（2026-12-22：A1–A5 工具整合＋B1–B4 RD-Agent 研究迴圈；254→261 tools、12→13 prompts；ledger `../bawan/2026-12-22-bawan-rtk-integration-ledger.md`）→ portfolio risk persistence（2026-12-23：快照儲存、警報歷史、確認機制；261→264 tools）→ risk metrics enhancement（2026-12-23：Historical VaR、Beta 暴露度計算；264→266 tools）→ analyst consensus（2026-12-24：get_analyst_consensus，Yahoo Finance 第三方彙總法人預估；266→267 tools）→ P1 roadmap（2026-12-24：options_compute_payoffs、technical_detect_patterns、post_market_briefing、backtesting_from_screener；267→271 tools）→ P2 roadmap（2026-12-24：get_pe_river_chart、get_company_health_check、價格警示四支（add/remove/list＋check）、screening_run_custom；271→278 tools）。

### 變更管理（範例）

上游 FinMind API 自 v3 退役、v4 .schema 漂移（新聞本文欄位消失）時，流程為：live 探查取證 → 漂移偵測器對齊現實（零行為變更）→ 人工裁示（Option A）→ 契約 erratum＋ledger 記錄。所有此類「上游漂移」都有完整證據鏈留檔。

### 檔案地圖

- `../bawan/FEATURE-MAP.md` — 功能地圖、覆蓋率與已知缺口
- `../bawan/*-porting-contract.md` — 各階段移植契約（等價性定義）
- `../bawan/*-ledger.md` — 決策 ledger（裁示、偏離、closeout）
- `../bawan/*-verification-report.md` — 驗證報告
- spec store：repo 內 `.wagui/stores/bawan/`（規格節點＋引用 digest＋audit log；引用路徑以 repo 上層目錄 `stock/` 為根，故帶 `bawan-mcp/` 前綴）

### 本機重現驗證

```bash
uv sync --extra dev
uv run pytest                  # 預設 suite（offline＋contract）
uv run lint-imports            # 分層契約
uv run ruff check .            # lint
uv run pytest -m integration tests/integration   # live 上游驗證（選跑）
```

---

## 6. 版權與授權

### 上游著作權（MIT）

bawan 為獨立專案，但含自兩個 **MIT 授權**上游專案移植/改作的程式碼；依 MIT 授權條款，於此保留其著作權宣告：

- **TWSEMCPServer（TWStockMCPServer）** — Copyright (c) 2024–2025 TWStockMCPServer Contributors — [MIT License](https://github.com/twjackysu/TWStockMCPServer)
- **MaverickMCP（maverick-mcp）** — Copyright (c) 2024 — [MIT License](https://github.com/wshobson/maverick-mcp)
- **twei** — Copyright (c) 2026 Nowng — [MIT License](https://github.com/nowng/twei)（總經 MCP server；以 copy＋attribution 方式合併為 `bawan/macro`，原 repo 凍存歸檔，git history 保留於工作區）
- **parallel-rtk** — MIT License（pyproject 宣告；向量化回測工具鏈，clean-room 重實作、參照 vectorbt 語義）——2026-12-22 整合移植來源（A1–A5 工具＋B1–B4 研究迴圈設計參照；symbols SQL／signals helpers／report 模板 verbatim 或改作移植）

### 本專案授權

**MIT 授權**。詳見 [LICENSE](LICENSE) 檔（Copyright (c) 2026 Nowng）。

### 資料來源條款

本伺服器僅讀取各機構公開之市場資訊，不對上游資料主張任何權利；使用受各來源條款規範：

- 證交所（TWSE）、櫃買中心（TPEx）、期交所（TAIFEX）、公開資訊觀測站（MOPS）、集保結算所（TDCC）、投信投顧公會（SITCA）、國發會、中央銀行：各該機構之開放資料/網站使用條款。
- FinMind：需自行取得 API token，受 FinMind 服務條款規範。
- Anue/中時新聞搜尋：使用公開 JSON 端點，內容著作權屬原媒體。
- SearXNG：自架例項，遵其部署條款。

### 免責宣告

本伺服器提供之資料與分析僅供參考，**不構成任何投資建議**；投資決策請自行評估風險並參閱官方公告。
