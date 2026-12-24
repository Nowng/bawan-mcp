# bawan-mcp 技術分析／演演算法交易支援度評估與對照表

日期：2026-12-18
方法：researcher 子代理實際盤點 bawan-mcp 原始碼（237 tools 逐一驗證）＋網路調查業界標準工具（TA-Lib、pandas-ta、主流回測框架、組合最佳化、因子研究、部位管理）。
結論等級：✅ 足夠 ／ ⚠️ 部分足夠 ／ ❌ 缺口

---

## 一、總體結論

**bawan-mcp 是「臺股市場資料＋單股技術分析＋規則式回測」的堅實伺服器，但距離「演演算法交易工作流」的完整支援仍有結構性缺口。**

- 強項：日線資料深度（數十年）、三大法人／資券／融資餘額／當沖／董監事籌碼、選擇權未平倉與法人部位、12 支回測工具（vectorbt 引擎＋walk-forward＋蒙地卡羅＋ML 策略）、21 支portfolio 風險工具（ATR 部位計算、regime 調整、風險儀錶板）、8 支篩選、15 支經總經。
- 核心缺口（依對演演算法交易的重要性排序）：
  1. **指標計算面太窄**：僅 8 個公式（SMA/EMA/RSI/MACD/ATR/布林/ stochastic/ADX），無通用指標工具、無蠟燭型辨識、無Ichimoku/OBV/Keltner/VWAP 指標化。
  2. **無個股盤中／tick 資料**（僅期權近 30 日分鐘線）。
  3. **無多時間框架**（全部日線，無 resample）。
  4. **無組合最佳化**（無 mean-variance/Black-Litterman/HRP）。
  5. **無因子研究工具**（無 IC/RankIC/分層回測）。
  6. **無訊號監控／預警迴路**（全部 on-demand，read_only 設計）。
  7. 篩選器 universe 在乾淨安裝時無法填充（P2 已知缺口：錯誤訊息指向未註冊的工具）。

---

## 二、對照表：能力域 × 業界標準 × bawan 現況

### 1. 資料供給（OHLCV）

| 需求 | 業界標準 | bawan 現況 | 評估 |
|---|---|---|---|
| 個股日線（還原權息） | 本地 DB 或 API（FinMind、Tiingo、IB） | `get_adjusted_price_history` 每次 ≤12 個月、`get_stock_history` 月度端點可回溯數十年；**無本地價格 DB**，全部 live HTTP＋7 天網存 | ⚠️ 深度夠，但無本地落地、回測需反覆抓數 |
| 個股盤中／tick | FinMind 內線、TWSE MI_MARG、IB、券商 API | ❌ 無（僅 `get_futures_intraday` 期權分鐘線，近 30 日） | ❌ |
| 即時行情 | 串流／5 秒聚合 | `get_realtime_quote` 單股快照＋`get_real_time_trading_stats` 全市場 5 秒聚合 | ✅（非串流） |
| 指數 | TAIEX、分類指數、成分股 | TAIEX 日線任意月；分類指數日收；**無成分股清單**；TAI50/FSPI 僅最新 20 筆 | ⚠️ |
| 總經 | FRED、主計處、金管會 | macro.db 581MB、298 指標、340 萬筆 observations、1960→2026 | ✅（需手動 `macro_sync`） |
| 資料時效管理 | 排程更新＋品質監控 | 無排程器；macro 同步靠手動 | ⚠️ |

### 2. 技術指標計算

| 需求 | 業界標準 | bawan 現況 | 評估 |
|---|---|---|---|
| 通用指標庫 | **TA-Lib**（~230 函式／10 類：Overlap 34、Momentum 66、Volume 13、Volatility 12、Cycle 8、Price Transform 6、Pattern 61、Statistic 14、Math Ops 11）；**pandas-ta**（150+ 指標＋60 蠟燭型） | `bawan/technical/frame_indicators.py` 僅 8 公式（自實作 pandas-ta `talib=False` 公式，無外部依賴）；`get_technical_indicators` 只暴露 MA5/10/20/60、KD、RSI14、MACD、布林、量 MA | ❌ **最大缺口**：無通用指標工具，客戶端拿原始 bar 需自算 |
| 指標暖機深度 | 全歷史 | `get_technical_indicators` 僅取 ~7 個月（≥30 bars）→ SMA200、長窗 ADX 實際不可用 | ❌ |
| 蠟燭型辨識 | TA-Lib CDL*（61 型）、pandas-ta（60 型） | ❌ 無 | ❌ |
| 支撐阻力 | 手動／SAR/pivot | `technical_get_support_resistance` 僅 30 bar observed low/high | ⚠️ |
| 訊號標籤 | 各框架內建 | `analyze_rsi/macd/trend`、`generate_outlook`（閾值 70/30 可 env 調整） | ✅ |

### 3. 回測引擎

| 需求 | 業界標準 | bawan 現況 | 評估 |
|---|---|---|---|
| 事件驅動回測 | backtrader（GPL）、zipline-reloaded（point-in-time、保守成交模型） | 無事件驅動；向量化的 `run_backtest` → vectorbt `Portfolio.from_signals` | ⚠️ 單一路徑 |
| 向量化回測 | vectorbt（NumPy+Numba）、bt | ✅ vectorbt（optional `[backtesting]` extra） | ✅ |
| 引數最佳化 | vectorbt 掃描（快數百倍） | `backtesting_optimize_strategy` grid search（sma_cross/rsi/macd/bollinger/momentum）；**legacy quirk：grid 迴圈套 fees 不套 slippage** | ⚠️ |
| walk-forward／蒙地卡羅 | zipline、自製 | `walk_forward_analysis`（window 252/step 63）、`monte_carlo_simulation`；皆單_symbol | ✅ |
| 多資產組合回測 | vectorbt 支援合併 equity curve | `backtest_portfolio` **各標的獨立回測後平均**——無合併 equity、無資金共享／跨標的相關性 | ❌ 重要缺口 |
| 成本模型 |  commissions、slippage、market impact | Flat fee/slippage 設定 | ⚠️ |
| ML 策略 | Qlib（model zoo）、自製 | 4 支 ML 工具（train_ml_predictor、ml_strategy_backtest、market_regimes、strategy_ensemble）＋8 個 ML 策略類別 | ✅ 超出一般水平 |
| 策略模板 | — | 12 規則模板（sma_cross、rsi、macd、bollinger、momentum、ema_cross、mean_reversion、breakout、volume_momentum、online_learning、regime_aware、ensemble） | ✅ |
| 策略解析（自然語言→程式） | — | `parse_strategy`（BYOK LLM，else 關鍵詞 fallback） | ✅ 獨特 |
| 偏差防制（look-ahead/survivorship 等六大失敗模式，Lopez de Prado） | shift(1)、point-in-time 成分股 | 未見系統性防制檔案；向量化引擎需自負 | ⚠️ |

### 4. 篩選器（Screener）

| 需求 | 業界標準 | bawan 現況 | 評估 |
|---|---|---|---|
| 估值篩選 | yass、FinNinja、TEJ | `get_stock_screener`（PER/PBR/殖利率/產業，live） | ✅ |
| 技術面篩選 | TC2000、Finviz | 3 個快照式 screen（bullish/bearish/supply-demand；MA50/150/200 對齊、量增、RSI 閘） | ⚠️ **universe broken**：只跑本地 `md_stocks` 表，無工具可填充（錯誤訊息指向未註冊工具，P2 已知） |
| 自訂規則／因子表示式篩選 | Qlib 表示式引擎、yass YAML | ❌ 無 | ❌ |
| 同業比較 | — | `get_industry_peers` | ✅ |

### 5. 組合最佳化與風險管理

| 需求 | 業界標準 | bawan 現況 | 評估 |
|---|---|---|---|
| 組合最佳化 | **PyPortfolioOpt**（mean-variance/Black-Litterman/HRP/CVaR/整股轉換）、**riskfolio-lib**（20+ 風險度量）、**skfolio**（sklearn 風格、WalkForward 樣本外） | ❌ 無任何最佳化器 | ❌ |
| 相關性分析 | 相關矩陣、協整、因子模型、分群 | `portfolio_correlation_analysis`（矩陣＋分散度判讀）；無協整/PCA/分群工具 | ⚠️ |
| 部位計算 | Fixed fractional（r=0.5–2%）、Kelly、**ATR-based sizing**（stop=k×ATR, k=1.5–3） | `portfolio_risk_adjusted_analysis`（ATR 部位/停損/目標）、Kelly 指標（回測內）、`regime_adjusted_size` | ✅ |
| 風險監控 | 風控漏斗（signal→portfolio→流動性） | risk dashboard、position risk check、risk alerts、regime classifier（趨勢/VIX/動能/廣度） | ✅（on-demand） |
| 績效追蹤 | pyfolio、quantstats | trade journal、positions、watchlist、strategy performance（bawan.db 持久化） | ✅ |

### 6. 因子研究（Factor Research）

| 需求 | 業界標準 | bawan 現況 | 評估 |
|---|---|---|---|
| IC/RankIC 測試 | **Alphalens**、AlphaPurify、factrix（FDR 控制） | ❌ 無 | ❌ |
| 因子預處理（Winsorize/中性化） | AlphaPurify（40+ 方法） | ❌ 無 | ❌ |
| 分層回測（quantile） | Alphalens | ❌ 無 | ❌ |
| 既有相近能力 | — | `macro_derive` ops（yoy/mom/pct_rank/zscore/spread/ratio/composite）為總經導向、無訊號標籤 | ⚠️ 可複用骨架 |

### 7. 選擇權分析

| 需求 | 業界標準 | bawan 現況 | 評估 |
|---|---|---|---|
| OI／法人部位 | — | 17 支 TAIFEX 工具（delta per strike、OI 變化、P/C ratio、法人/大戶部位） | ✅ |
| 隱含波動率曲面／其他 Greeks／定價模型 | OptionMetrics、自製 BS | ❌ 無 | ❌ |

### 8. 執行與監控（演演算法交易閉環）

| 需求 | 業界標準 | bawan 現況 | 評估 |
|---|---|---|---|
| 下單／execution | IB API、ccxt、QuantConnect/Lean | ❌ 無（**design choice**：全部 read_only_hint=True） | ❌（可理解） |
| 訊號監控／預警訂閱 | 排程掃描＋alert store | ❌ 無；訊號僅存在於 on-demand 分析 payload | ❌ |
| 排程更新 | cron/scheduler | ❌ 無（macro_sync 手動） | ❌ |

---

## 三、缺口優先順序建議（若要以 bawan 為演演算法交易基座）

| 優先 | 專案 | 理由／做法 |
|---|---|---|
| **P1** | 通用指標計算工具 | 把 `frame_indicators` 暴露為可配置工具（indicator+params+window），或引入 TA-Lib/pandas-ta 依賴。最高槓杆、最低成本——現有 8 公式骨架＋golden fixtures 已在。 |
| **P1** | 修復篩選 universe | 註冊遺失的 `market_data_get_price_history(_batch)` 或提供 `md_stocks` 填充工具（P2 已知缺口，錯誤訊息已指向幽靈工具）。 |
| **P2** | 合併式組合回測 | vectorbt 原生支援多標的 from_signals＋資金共享；改 `backtest_portfolio` 為真實組合 equity curve。 |
| **P2** | 多時間框架 resample | 週/月線工具（frame_indicators 已可吃任意序列，缺組裝層）。 |
| **P2** | 組合最佳化器 | 引入 PyPortfolioOpt（MIT、輕量）：mean-variance/HRP/整股轉換，補齊「資料→權重」最後一哩。 |
| **P3** | 因子研究工具包 | IC/RankIC＋分層回測，可複用 `macro_derive` 的多序列對齊骨架（`_aligned_series`）。 |
| **P3** | 盤中資料源 | 需新上游（FinMind 平臺有 intraday API 但 bawan 只接其新聞；或 TWSE 申報交付）。 |
| **P3** | 選擇權 IV/Greeks | 資料已齊（delta/OI），缺定價模型層（Black-Scholes 自實作即可起步）。 |
| **P3** | 排程器 | macro_sync＋篩選掃描＋訊號快照的 cron 化。 |
| 修補 | grid optimization 的 slippage quirk | `engine.py:371+` grid 迴圈套 fees 不套 slippage，與 `run_backtest` 不一致——應修正，否則最佳化結果過度樂觀。 |

---

## 四、來源

- TA-Lib 函式目錄（10 類 ~230 函式）：ta-lib.org / TA-Lib 官方檔案
- pandas-ta：github.com/twopirllc/pandas-ta（150+ 指標、60 蠟燭型、numba）
- 回測框架比較（vectorized vs event-driven、六大失敗模式）：Interactive Brokers Campus「A Practical Breakdown of Vector-Based vs. Event-Based Backtesting」；Stefan Jansen, *ML for Trading* ch.16「Strategy Simulation」；XMetheus「Vectorized vs Event-Driven Backtesting」
- 組合最佳化庫比較：AI Quant Nav / TradeBot Check / pythonparatrading「Riskfolio-Lib, PyPortfolioOpt, skfolio and bt」；optimalportfolios.readthedocs.io 套件比較
- 因子研究：Alphalens（quantopian）、AlphaPurify（github.com/eliasswu）、factrix（github.com/awwesomeman）、yass（github.com/jamesjxliao）
- 部位計算／風險：Fixed fractional、Kelly criterion、ATR-based sizing、risk funnel（業界通則）；Turtle System 1（r=1%、stop=2×ATR）
- bawan 實況：researcher 子代理 del_mxs6g1cn_lc6o 對 bawan-mcp 原始碼的逐檔驗證（237 tools in-process 列舉；`bawan/technical/`、`bawan/backtest/`、`bawan/screening/`、`bawan/portfolio/`、`bawan/derivatives/`、`bawan/macro/`）