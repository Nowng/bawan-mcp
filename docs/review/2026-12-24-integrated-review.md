# bawan-mcp 功能比對整合審查（2026-12-24）

> 本文整合三份審查：
> 1. `2026-12-24-market-software-landscape.md`（另一 agent：外部軟體景觀，14 維度 A–N 框架）
> 2. `2026-12-24-bawan-gap-analysis.md`（另一 agent：逐維度缺口分析＋倉庫審計）
> 3. `docs/survey-market-software.md` + `docs/feature-comparison.md`（本 agent：11 軸線調研＋比對）
>
> 結構：§1 對前兩份 review 的審查結論 → §2 整合後的功能景觀摘要 → §3 整合比對表 →
> §4 整合缺口優先序 → §5 倉庫健康審計（含本 agent 獨立驗證結果）。
> 判定符號沿用：✅ 完整／超越　🟡 部分　❌ 缺口　➖ 設計差異（定位不同，非缺陷）

---

## 1. 對另一 agent 兩份 review 的審查結論

### 1.1 事實查證（本 agent 已獨立驗證）

| 宣稱 | 驗證結果 |
|------|---------|
| `pyproject.toml:56` 依賴包名錯誤：`pypfopt` 不存在於 PyPI | ✅ **確認**。`pypi.org/pypi/pypfopt/json` → 404；`PyPortfolioOpt` → 200。一行修正。 |
| 工具手冊宣稱 267 支、實際 `###` 條目 266；缺 `market_data_list_symbols` 條目 | ✅ **確認**。`grep -c '^### ' skills/bawan-mcp.md` = 266；`grep '^### market_data_list_symbols'` 無結果；原始碼 `bawan/market_data/history/symbols.py` 已註冊；`tests/macro/test_tools_registration.py:58` 斷言 267。 |
| §2 標題「21 支」與索引表計數 22 不一致 | ✅ **確認**。`skills/bawan-mcp.md:250` 為「## 2. 個股行情與交易（21 支）」，但 :34 索引表寫 22 且已含 `market_data_list_symbols`。 |
| `uv.lock` 過期（extras 新增後未 re-lock） | ⚠️ 未獨立重跑（受 #1 阻塞），但與 #1 互為因果，可信度高。 |

### 1.2 品質評價

**landscape 檔案（外部基準）**：
- 優點：覆蓋面廣（含威達 AWTL、股譯 GUYI、Amsflow、Tradytics、Trade Ideas、Clear Tape 等本 agent 未及的工具）；14 維度框架比本 agent 的 11 軸線更細，特別是把「E 分支主力」「H 盤後簡報」「M AI 能力」「N 資料工程」獨立成維——這正是 bawan 作為 MCP 的定位軸，**採納此框架**。
- 弱點：部分來源未附連結細節或無法獨立核驗（宣告網 sanwu.com.tw 實為新聞網站、「米他 MiTa」「奇狐 ChieFox」等描述查證不易）；**漏了市佔最高的三竹股市**（綜合看盤端漏列，僅本 agent 的 survey 有）；轟天雷 URL（hontian.com.tw）與本 agent 查到的官方頁（yunfar.com.tw/GBSTYPE/after.html）不一致，引用時以官方頁為準。

**gap-analysis 檔案（bawan 比對）**：
- 品質高：逐維度附工具名對照、缺口分 P1/P2/P3 並附工量估計、倉庫審計四項發現（本 agent 已驗證三項屬實）。
- 與本 agent survey 比對互補：本 agent 的「自訂選股組合器」「河流圖/財報健檢模型」建議在對方檔案中對應 G 維度與 P2 項，語意一致。
- 小修正：對方 §2-B 說 TA-Lib 策展目錄「未含型態偵測（待確認）」——TA-Lib 確實有 CDL* 家族，bawan 的 40 個策展函式目錄不含；此為策展選擇而非技術限制，P1-3 提案正確。

### 1.3 整合裁示

- **框架**：採納 landscape 的 14 維度（A–N）取代本 agent 的 11 軸線。
- **比對表**：以 gap-analysis 的逐維度表為主體（工具對照最完整），本 agent 的 FEATURE-MAP 裁示（A8 全球行情不採用、`get_block_trades_daily` 排除）作為「➖ 設計差異」依據補入——兩份檔案結論一致，無衝突。
- **補強清單**：合併雙方提案去重（見 §4）。
- **來源**：landscape 來源清單 + 本 agent survey 來源（AUME、StockFeel、UpToGo、CMoney、三竹、財報狗、Goodinfo、永豐大戶投報導）互補保留。

---

## 2. 整合後功能景觀（基準摘要）

四類軟體定位光譜（採納 landscape）：
1. **綜合看盤下單端**（元大精英、群益策略王、凱基 K-Guru、永豐 CRMAN、**三竹股市**〔補入〕）：看盤＋交易＋部位，期權分析深。
2. **選股/籌碼研究平臺**（XQ、CMoney 股EX/籌碼K線、富貴贏家、威達 AWTL、轟天雷盤後版）：選股器、分點籌碼、雲監控、回測——**付費模組差異化地帶**（XQ 籌碼 NT$500/月、分點表、主力成本）。
3. **免費資訊入口**（Goodinfo、財報狗、Anue）：財報/股利/新聞聚合。
4. **AI 新工具**（股譯、問財、Perplexity Finance、股神晚間報告）：自然語言選股、盤後覆盤自動簡報——**與 bawan「LLM 即 UI」定位最直接對標的一類**。

海外標竿：AmiBroker（組合級回測）、Tradytics（期權流回測）、Koyfin/TC2000/TrendSpider（篩選＋自動型態）。

六大趨勢（採納 landscape §6）：AI 自然語言化、雲端監控推播、籌碼分點差異化、期權工具平民化、**盤後自動化簡報**、無未來函式回測。bawan 的定位恰好壓在趨勢 1、5、6 上（宿主 LLM 提供自然語言；playbook+scheduler 可做盤後自動化；回測引擎完備），缺口集中在 2、3 的付費資料地帶與 4 的呈現層。

---

## 3. 整合比對表（14 維度）

| 維度 | 判定 | 摘要（詳見 gap-analysis §2 逐維度表） |
|---|---|---|
| A 大盤與指數總覽 | ✅臺股／❌全球➖ | 指數、漲跌家數、成交熱度齊全（15 支＋macro）；缺類股熱力/輪動視覺化（宿主渲染）；A8 全球行情為 FEATURE-MAP 裁示不採用（產品決策） |
| B 個股行情與圖表 | 🟡 | 日/週/月/年K、還原文、即時報價、技術指標、TA-Lib 40 函式 ✅；Tick/分時 ❌（需授權 feed，結構性）；畫圖 ➖；K 線型態 ❌→P1-3 |
| C 基本面 | ✅ 強項 | MOPS 三表、月營收、EPS、估值、股利、同業、audit variance、法人預估共識（get_analyst_consensus）；缺河流圖/健檢燈號等加值模型→P2 |
| D 籌碼面 | ✅ 強項 | 三大法人、外資持股、資券、借券、當沖、大戶、股權分散、內部人、鉅額、庫藏股全覆蓋；缺連買連賣專屬工具（可組裝） |
| E 分支主力/分點 | ❌ 最大資料缺口 | 分點進出、主力庫存成本、大單逐筆、價位量全無——主流付費模組地帶（轟天雷/威達/XQ/CMoney 分支法人）→P2-6 |
| F 選擇權/期貨 | ✅ 強項 | TAIFEX 日報、法人/大戶部位、PCR、**IV/Greeks/IV 曲面**（零售少見，元大 6666 層級）；缺策略組合損益模擬打包→P1-2 |
| G 選股與告警 | 🟡 | 固定 rubric 選股（bullish/bearish/supply_demand）✅；缺自訂條件組合器（➖：宿主 LLM 可組合，但無 reusable screen 儲存）、型態選股 ❌、選股回測橋接→P1-4、推播 ❌（pull 式本質） |
| H 盤後分析與簡報 | 🟡 | 6 playbook＋13 prompt 提供流程骨架；無一鍵日報組裝與推播→P1-1 |
| I 回測與策略研究 | ✅ 超越主流 | 14 支回測（walk-forward、蒙地卡羅、ML、ensemble、HTML 報告）＋3 支因子（IC/Quantile/Turnover）＋research_loop ledger——AmiBroker 層級 |
| J 投資組合管理 | ✅ 超越主流 | 27 支：watchlist、交易日誌、VaR/Beta/correlation、PyPortfolioOpt 最佳化、regime-adjusted sizing |
| K 新聞與情緒 | 🟡 | TWSE 新聞、重大訊息、法說會中繼 ✅；sentiment 依賴選裝；社群熱度 ❌（P3） |
| L 總經 | ✅ 超越主流 | 15 支（7 官方來源、本地快取、FTS 搜尋、派生計算）——零售軟體僅燈號圖 |
| M AI 能力 | ✅➖ | bawan 即 MCP：宿主 LLM＝自然語言引擎，267 支工具＝語彙；缺事件預測/知識圖譜（問財層） |
| N 資料工程 | ✅ | scheduler 4 支、交易日感知快取、research_loop、READ_ONLY 註冊＋契約測試 |

**相對優勢**（採納 gap-analysis §4）：官方源廣度（TWSE/TPEx/MOPS/TAIFEX/CBC/集保/主計）、公司治理 40 支、ESG 17 支、量化研究基礎設施、總經快取、MCP 原生（LLM 即 UI＋契約測試）。

---

## 4. 整合缺口優先序（去重合併）

### P1 — 高價值、既有原料可做（S–M 工量）

| # | 提案 | 來源 | 主流參照 |
|---|------|------|---------|
| 1 | `daily_report_generate` 盤後日報組裝（指數＋漲跌家數＋法人＋重大訊息＋自選股→md/HTML，配 scheduler） | gap | CMoney 晚間報告、股譯簡報、宣告體檢 |
| 2 | `options_payoff` 期權策略損益計算器（legs→損益線/最大風險/Greeks 聚合，Black-76 原語已齊） | gap | 元大 6666、Tradytics |
| 3 | `pattern_scan` K 線型態偵測（吞噬/三兵/十字星…；評估 TA-Lib CDL* 入策展目錄或自實作） | gap＋survey | Amsflow 1718 型態、富貴/XQ 型態選股 |
| 4 | `screening_backtest` 選股條件回測橋接（條件→歷史命中率，橋接 factor_ic/quantile） | gap＋survey | XQ 選股評測、Clear Tape |
| 5 | 檔案/依賴一致性修正（`pypfopt`→`PyPortfolioOpt`、補 `market_data_list_symbols` 條目、修 §2 計數、re-lock） | gap（本 agent 已驗證屬實） | — |

### P2 — 中價值、需新管線或產品決策

| # | 提案 | 工量 |
|---|------|------|
| 6 | 分點/分支籌碼資料源（先確認 TWSE 公開資料授權與粒度）＋ `get_branch_trading_*` | M–L |
| 7 | 價格/事件警示：`price_alert_check`＋`event_watch_check`（watchlist＋閾值/事件規則，scheduler 輪詢；push 需宿主通道） | M |
| 8 | 加值基本面模型：本益比河流圖、財報健檢評分（既有原料可算） | S–M |
| 9 | 自訂選股欄位目錄/open criteria（對齊 XQ 條件組合心智；原料已齊，主要是介面） | S–M |
| 10 | 全球市場行情（FEATURE-MAP A8 已裁示不採用；若方向改變，yfinance 基礎可重啟） | 產品決策 |

### P3 — 結構性限制（記錄為已知邊界）

Tick 逐筆/分時（需授權 feed）、籌碼分佈價位量（近似值會誤導）、自訂公式 DSL（宿主 LLM 即公式引擎，以 playbook recipe 取代）、社群輿情（爬取脆弱）、視覺化（宿主渲染）。

---

## 5. 倉庫健康審計（整合＋本 agent 驗證）

| # | 發現 | 驗證 | 狀態 |
|---|------|------|------|
| 1 | `pyproject.toml:56` `pypfopt>=1.6,<2` 包名錯誤（PyPI 正名 `PyPortfolioOpt`） | ✅ 本 agent curl 確認 404/200 | ✅ 已修正（2026-12-24） |
| 2 | `uv.lock` stale（extras 新增後未更新），乾淨環境啟動失敗 | ⚠️ 未重跑，可信 | ✅ 已 re-lock；`uv sync --frozen --all-extras` 透過 |
| 3 | `skills/bawan-mcp.md` 宣稱 267、實際 `###` 266；缺 `market_data_list_symbols` 條目；§2 標題「21 支」vs 索引 22 | ✅ 本 agent grep 確認 | ✅ 已修正：補條目、§2→22、§9 索引 20→21；`###` 總數 267 |
| 4 | README 探針「267 tools」無法在本環境執行 | 受 #1/#2 阻塞 | ✅ 修 #1/#2 後 `pytest tests/macro/test_tools_registration.py` 18 passed（含 267 斷言）；portfolio 測試 531 passed |

## 6. 結論（整合版）

- **資料面**：bawan-mcp 覆蓋主流盤後軟體約 85–90% 資料查詢功能，基本面/籌碼/期權/總經/治理/ESG 六面向超越多數零售軟體；唯一結構性缺口是**分點/分支籌碼與 Tick 級資料**（主流付費模組地帶，E 維度）。
- **工具面**：選股→回測→因子→組合→排程→研究迴圈構成完整策略研究工廠，超越 AmiBroker 以外所有臺股零售軟體。
- **體驗面**：圖表/推播/公式編輯器/一鍵日報是看盤軟體的留存價值；bawan 把這層交給宿主 LLM 方向正確，但 **P1 五項（日報、期權損益、型態、選股回測橋接、檔案修正）以極小工量補上「盤後分析體驗」最後一公里**。
- **倉庫健康**：#1（包名 bug）與 #3（檔案計數）已驗證屬實且都是一行級修正，建議儘速處理以維持「267 支工具」的可重現性。