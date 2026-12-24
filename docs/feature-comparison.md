> **已整併**：本檔案已整併至 `docs/review/2026-12-24-integrated-review.md`
> （採納 landscape 檔案的 14 維度框架，並補入 FEATURE-MAP 設計差異裁示與 P1–P3 去重清單）。

# bawan-mcp 與主流盤後分析軟體功能比對

> 外部基準：`docs/survey-market-software.md`（2026-12-24 調研）
> bawan-mcp 現況：267 支 MCP 工具 / 13 個 prompt / 13 個 domain 套件（見 README、`skills/bawan-mcp.md` 工具目錄、`docs/FEATURE-MAP.md`）
> 結論日期：2026-12-24

## 總評

bawan-mcp 定位是「AI agent 的臺股盤後分析資料層 + 研究工具層」，不是看盤 App。以
`docs/survey-market-software.md` 的 11 條功能軸線衡量：

- **資料覆蓋面：約 85–90% 對齊主流盤後分析軟體**，籌碼面、基本面（含 ESG/治理）、
  衍生品、總經四塊甚至**超出**多數免費軟體的顆粒度。
- **缺口集中在「呈現層」與「互動層」**：圖形化（熱力圖/K 線圖/河流圖）、即時警示推播、
  圖上畫線、下單執行——前四項屬設計定位（唯讀、無 UI），最後一項明確不在 scope。
- 另一類缺口是**進階加值分析**：選股評測、主力成本推算、法人預估深度、策略選股引擎。

分級說明：✅ 對齊或超出 / 🟡 部分覆蓋 / ⬜ 缺口（設計性） / ❌ 缺口（可補強）。

## 逐軸線比對

| # | 主流功能軸 | bawan-mcp 對應 | 評級 | 說明 |
|---|-----------|---------------|------|------|
| A | 行情與市場總覽 | 指數（TAIEX/T50/小型/總報酬）、成交值、漲跌統計、前 20 大成交量、休市曆、TWSE 事件/新聞 | ✅ | 官方來源齊全；缺熱力圖、類股相對輪動軌跡（可用原始資料在 agent 端繪製，非資料缺口） |
| B | 技術分析 | MACD/RSI/KD/布林、支撐壓力、完整掃描、`technical_compute_indicator`（TA-Lib 選裝 40 函式）、`technical_resample`、還原權息序列 | ✅ | 指標引擎覆蓋主流常用集；缺 K 線型態庫（酒田戰法等）與自設公式引擎——型態辨識可由 agent 依規則實作 |
| C | 籌碼面 | 三大法人（上市/上櫃/期貨/選擇權分檔）、外資持股、融資融券、借券、鉅額、內部人、集保股權分散、當沖標的、零股 | ✅ | 覆蓋**最完整**的一塊；缺「券商分點明細/主力庫存成本」（轟天雷、富貴贏家引以為傲的市場獨有資料，TWSE 分點報表可擴充）；缺籌碼圖表化（呈現層） |
| D | 基本面與財務 | MOPS 三大報表、月營收、EPS 統計、股利/除權息、估值比率、獲利能力分析、盈餘達成率、同業比較、ESG 17 項、治理 40 項、法人預估共識（Yahoo） | ✅ | 遠超 Goodinfo/財報狗免費層；缺**加值模型**：財報健檢燈號、本益比河流圖、合理股價區間——可由既有原料計算 |
| E | 選股 | `get_stock_screener`、`screening_get_all/bullish/bearish/by_criteria/supply_demand/run_screens`（動能/分數/供需 rubric） | 🟡 | 有固定策略選股引擎，但**無自訂條件組合器**（XQ 2,000+ 條件、CMoney 跨表篩選）；缺選股評測（回測勝率驗證）——`backtesting_*` 可部分補位；缺文字探勘熱點選股 |
| F | 期貨與選擇權 | TAIFEX 日報、法人/大戶部位、PCR、選擇權 delta/OI 變化、保證金、日內行情、`options_implied_volatility/greeks/iv_surface` | ✅ | 含 IV/Greeks/IV surface，**超出**零售軟體（策略王的十大策略為其加值模型）；缺期權策略組合建議 |
| G | 警示與通知 | `portfolio_get_risk_alerts`、`portfolio_risk_alerts_list`（VaR/風險門檻觸發） | 🟡 | 僅風險型警示；無到價警示、無推播通道（定位使然：無 App、無即時輪詢）；agent 端可用 scheduler + 警示規則組合替代 |
| H | 投資組合與 watchlist | `portfolio_*` 27 支：watchlist CRUD、交易日誌、風險儀錶板、VaR、beta、correlation、PyPortfolioOpt 最佳化、regime-adjusted sizing、策略績效 | ✅ | 這是一般看盤軟體沒有的**量化portfolio層**，強項 |
| I | 回測與量化 | `backtesting_*` 14 支：run/compare/optimize/ensemble、walk-forward、Monte Carlo、ML 策略、HTML 報告、signals 匯出；`factor_*` IC/分組/換手 | ✅ | 達到 XQ 回測甚至研究級（factor 分析為 XQ/三竹所無） |
| J | 新聞資訊與研究 | TWSE 新聞、公司重大訊息、法說會、股東會、`research_*`（選裝：個股/情緒/綜合）、`research_loop_*`（實驗 ledger）、13 個 prompt | 🟡 | 官方資料齊；缺研究報告庫與社群聲量；`research_analyze_sentiment` 依賴選裝來源（FinMind/SearXNG） |
| K | 總經與跨市場 | `macro_*` 15 支：景氣迴圈、出口動能、利率曲線、信用條件、市場估值、情緒、全球環境（7 官方來源、本地 SQLite） | ✅ | 強項，免費軟體少有的整齊總經層 |

## 設計性排除（不列為缺口）

依 `docs/FEATURE-MAP.md` 既有裁示，以下為**明確不做**，非差距：

- 下單執行、智慧單、帳戶管理（唯讀定位；A8 美股/全球行情不採用，僅保留法人預估共識一例外的例外）
- 即時盤中資料流、警示推播（盤後分析定位）
- 圖形化 UI、畫線、K 線繪圖（呈現層交給 agent 前端／圖表工具，MCP 只出資料與計算）

## 建議補強清單（依投報率排序）

1. **券商分點明細／主力成本**（籌碼面 A 級缺口）：TWSE 個股分點進出表（BFlyu 類）尚無對應工具；這是轟天雷/富貴贏家/三竹共同的「市場獨有資料」賣點，且完全符合盤後場景。
2. **選股條件組合器**：提供欄位目錄＋布林組合查詢工具（或開放 `screening_get_by_criteria` 的欄位白名單），對齊 XQ/CMoney 的自訂篩選心智模型；raw 原料（C/D 軸）已齊，主要是介面問題。
3. **K 線型態庫**：酒田戰法/常見型態規則引擎（`technical` 包內擴充），富貴贏家/XQ 型態選股的資料層對應。
4. **加值基本面模型**：河流圖（滾動本益比通道）、簡易財報健檢評分——用既有 `get_company_*` 原料即可算。
5. **選股評測**：把 `screening_*` 產出接到 `backtesting_*` 的勝率驗證捷徑（一支 wrapper 工具）。
6. （低優先）期權策略組合建議、熱點文字探勘選股——加值模型性質，非資料缺口。

## 一句話結論

以「盤後分析軟體」標準衡量，bawan-mcp 的**資料與分析引擎已達主流付費軟體水準**
（籌碼/衍生品/總經/組合量化甚至超出），真正落後的是**呈現互動層**（圖、警示、自訂
篩選 UX）——前者是定位使然不必追，後者中只有「分點明細、自訂選股、型態庫」三項
值得以 MCP 工具形式補齊。