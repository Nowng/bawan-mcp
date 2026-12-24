# Phase 3c 前置探測報告：選擇權 IV/Greeks 資料源（2026-12-18）

> Roadmap §3c（`../../../docs/design/2026-12-18-bawan-ta-algo-roadmap-plan.md`:59-70）裁定的前置步驟：
> ①FinMind 選擇權日成交 tier 實測 ②TAIFEX openapi 盤點。
> 探測結果決定 3c 交付形態（完整 IV 曲面 vs 降級 pricer＋Greeks）。
> 探測日期 2026-12-18，使用 repo `.env` 之 `FINMIND_API_TOKEN`（免費註冊層，token 尾碼 fXwxwi8A）。

## 探測結果摘要

| # | 探測項 | 結果 | 結論 |
|---|--------|------|------|
| 1 | FinMind `TaiwanOptionDaily`（選擇權日成交） | ✅ 200 success，免費層可取 | **日頻選擇權價格可行** |
| 2 | FinMind `TaiwanOptionTick`（選擇權逐筆明細） | ⛔ 400 `"Your level is register. Please update your user level"` | tick 級為 Sponsor 層 datasets——與 3b 盤中即時暫緩裁決一致，不影響 3c |
| 3 | FinMind `TaiwanFuturesDaily`（data_id=TXF） | 200 但 data 空 | 標的價不靠此源；改用既有 TAIFEX 整合（見下） |

## 探測 1 細節：TaiwanOptionDaily（免費層）

- 端點：`GET https://api.finmindtrade.com/api/v4/data?dataset=TaiwanOptionDaily&data_id=TXO&start_date=...&end_date=...`，`Authorization: Bearer {token}`。
- TXO 單日（2026-12-16）共 6,660 列；trading_session 含 `day`/`after_market`/`position` 三種，day-session 3,476 列。
- 欄位：`date, option_id, contract_date, strike_price, call_put, open, max, min, close, volume, settlement_price, open_interest, trading_session`。
- 完整性（2026-12-16 day-session）：`settlement_price>0` 2,718/3,476 列；`open_interest>0` 2,294 列；`close>0` 1,259 列——有成交契約的結算價齊備，IV 曲面可算（無成交契約 naturally 跳過）。
- 資料品質背書：FinMind 官方品質報告（2026-12-03 檢測）涵蓋率 100%、與官方公開資料交叉核對一致（https://finmind.github.io/DataQuality/TaiwanOptionDaily/）。
- FinMind 衍生性商品共 19 種 datasets；方案層級：Free 47 種／Backer 84／Sponsor 103（https://finmind.github.io/Pricing/）。`TaiwanOptionDaily` 實測落在當前免費層。

## TAIFEX openapi 盤點（既有整合，零新增依賴）

`bawan-mcp/bawan/derivatives/taifex/` 現有 10 模組，3c 直接可用的：

| 模組 | 端點/工具 | 3c 用途 |
|------|-----------|---------|
| `options_analytics.py` | `DailyOptionsDelta`＋`va01`（OI change）→ `get_options_delta` | **官方 delta 交叉驗證**（roadmap 指定驗證路徑） |
| `daily_market_report.py` | 期貨日行情（TX  settlements）→ `get_daily_futures_market_report` | **標的期貨價格 F**（Black-76 輸入） |
| `daily_market_report.py` | 選擇權日行情 → `get_daily_options_market_report` | 替代/互補 FinMind 日頻價格源 |

其餘模組（put_call_ratio、trading_statistics、institutional_*、large_traders_oi、margin、futures_position、intraday）與 3c 無直接關係，不重複列出。

## 3c 交付形態判定

**結論：完整 IV 曲面可交付，降級預案不觸發，不需要 Sponsor。**

資料路徑（全零新增執行期依賴）：

```
選擇權日價格（FinMind free 日線 或 TAIFEX 選擇權日行情，二為主一為備）
標的期貨結算價 F（既有 TAIFEX get_daily_futures_market_report, TX）
無風利率 r（無免費即時源 → 引數化暴露，檔案標明預設值與假設）
        ↓
Black-76 純 numpy pricer（牛頓法解 IV，不引 scipy——延緩 [portfolio-opt] extra 的 scipy 約束）
        ↓
options_implied_volatility / options_greeks / IV 曲面
        ↓
官方 delta 交叉驗證（既有 get_options_delta, DailyOptionsDelta）
```

## 未決事項（送人審時一併裁決）

1. r 的預設值：建議 1.75%（可依引數覆蓋），或要求必傳。
2. 價格源主備順序：FinMind 免費日線（整批、含 OI）vs TAIFEX 選擇權日行情（既有整合、但 TXO 月逾 23,000 列需分頁）——建議 FinMind 主、TAIFEX 備。
3. IV 曲面形態：單日全履約價曲面（call+put）為 v1 交付；期限結構（多到期日堆疊）同曲面引數化支援。
