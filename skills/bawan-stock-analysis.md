# bawan 個股技術面分析 Playbook

> **用途**：分析單一股票的價格趨勢、技術指標、量能與關鍵價位；若該股有股票期貨，加上市場部位資料一併研判。
> **讀者**：小型語言模型。照步驟呼叫工具，不要跳步、不要憑記憶編造資料。
> **引數與工具明細**：全部以 `bawan-mcp.md` 為準；本檔案只講分析流程與判讀規則。
> **策略研究延伸**：若需系統性驗證假說（登記→回測→factor 評估→發現），照 `bawan-research-loop.md` 走。

## 分析方法論（來源）

1. **技術訊號需與基本面合併使用**（Lo, Mamaysky & Wang 2000, *Journal of Financial Economics*）：技術型態本身不具獨立預測力，應作為「確認與timing」訊號，結論須與基本面互相印證。
2. **動能效果**（Jegadeesh & Titman 1993）：3–12 個月的相對強弱具有延續性；近 6–12 個月漲幅領先大盤的個股，短中期傾向續強（反轉除外，須由量能與法人行為確認）。
3. **機構技術分析實務**（趨勢＋支撐壓力＋量能確認）：
   - 趨勢定義：高點與低點同步墊高＝上升趨勢；縮量突破＝可信度低。
   - 量能確認：價漲量增＝健康；價漲量縮＝背離警戒；價跌量增＝恐慌或法人出貨。
   - 相對強弱（RS）：個股相對大盤與同業的強弱，是選股的核心過濾條件。

## 分析流程

### Step 0 可交易性與風險檢查（必做）

```text
get_stock_daily_trading(stock_no="代號")     # 是否暫停交易、當日成交
get_today_notice_stocks(name="公司名")       # 是否為注意股票
get_market_disposal_stocks(name="公司名")    # 是否為處置股票
get_suspended_trading_stocks(name="公司名")  # 是否暫停交易
```
判讀：任一風控清單命中＝在報告最顯眼處警告，且不得給買進建議。上櫃股改用 `get_otc_disposal_stocks(stock_no="代號")`。

### Step 1 長期趨勢（還原股價）

```text
get_adjusted_price_history(code="代號", start_month="12個月前YYYYMM", end_month="本月YYYYMM")
```
判讀規則：
- **一律用還原後價格**判讀趨勢（未還原價格在除權息日會產生假跳空）。
- 趨勢結構：最近高低點是否墊高／下移；價格相對區間高低點的位置；月級別趨勢方向。

### Step 2 短期K線與月線

```text
get_stock_history(stock_no="代號", date="今日YYYYMMDD")   # 近一月日K（兩個引數都必填）
get_stock_monthly_average(stock_no="代號")                # 本月每日收盤與月平均
```
判讀規則：日線看短線態勢（近 5–10 日），月線看中線成本；股價月線之上＝中強，之下＝中弱。

需要自訂頻率的週K／月K（例如近 2 年週線結構、月末收盤連線）時，用日K重取樣：
```text
technical_resample(symbol="代號", freq="W")    # 週線；freq="ME" 為月線
```
`start_date`／`end_date`（"YYYY-MM-DD"，含端點）可省略（預設近 default_days 天）；資料不足或無價格歷史時回 `status: "error"`。

### Step 3 技術指標全套掃描

```text
technical_get_full_technical_analysis(ticker="代號")   # 趨勢＋所有指標一次返回
```
需要細節時再單獨呼叫：
```text
technical_get_macd_analysis(ticker="代號")
technical_get_rsi_analysis(ticker="代號")
technical_get_support_resistance(ticker="代號")
```
判讀規則：
- RSI > 70 超買、< 30 超賣（僅為警戒，不是反向保證）。
- MACD：DIF 與 DEA 的交叉方向與收斂／發散；柱狀圖縮短＝動能減速。
- 支撐壓力以工具回傳為準，報告列出最近一組支撐與壓力價位。

若部署已安裝 `[indicators]` extra（TA-Lib），可用標準指標庫補強：
```text
technical_indicator_info()                    # 型錄：40 個策展函式＋引數＋暖機根數
technical_compute_indicator(ticker="代號", indicator="ATR")   # BBANDS/STOCH/OBV 等
```
未安裝時這兩支工具不存在，照上方內建工具判讀即可，不影響報告流程。

### Step 4 量價確認

```text
get_stock_daily_trading(stock_no="代號")   # 今日量、值、成交條件
get_stock_history(stock_no="代號", date="今日YYYYMMDD")  # 近一月每日量
```
判讀規則（方法論 3）：把 Step 3 的指標結論逐一與量能對照；無量支撐的突破在報告中降權。

### Step 5 相對強弱

```text
get_industry_peers(code="代號")            # 同業估值與漲跌對比
get_stock_price_changes(limit=50)          # 全市場漲幅排行（確認個股位置）
get_market_index_info(category="major")    # 大盤基準
```
判讀規則：個股強於大盤且強於同業＝RS 領先（動能效果支援續強）；反之落後。

### Step 6 期貨部位疊加（個股有股票期貨時必做）

```text
get_daily_futures_market_report(contract="股票代號")   # 該股所有股票期貨契約：未沖銷、成交、法人參與
get_stock_futures_margin(stock_code="股票代號")        # 保證金率與分組級距
get_large_traders_futures_oi(contract="該期貨契約")    # 大額交易人未沖銷部位（若契約名符合）
```
判讀規則：
- 若回傳「沒有股票期貨」＝該股無期貨，註明「無衍生品疊加資料」後跳過，**不得改抓其他契約冒充**。
- 未沖銷量增加＋股價漲＝新多資金進駐；未沖銷增加＋股價跌＝新空資金；未沖銷減少＝部位平倉（趨勢可能收尾）。
- 保證金率調高＝交易所降槓桿，屬風險訊號。

### Step 7 選擇權（說明限制）

本伺服器**沒有個股選擇權**（期交所選擇權為 TXO／TEO／TFO 等指數型）。個股層級的選擇權情緒分析：
- 以 `get_put_call_ratio()`（全市場 PCR）作總經情緒背景；
- 個股方向性部位以 Step 6 股票期貨替代；
- 指數層級完整選擇權分析見 `bawan-stock-option-analysis.md`。

### 組合層延伸（可選）

個股分析完成後若需要多股配置建議，可用組合最佳化工具（需部署安裝 `[portfolio-opt]` extra；未安裝時此工具不存在，跳過本節即可）：
```text
portfolio_optimize(tickers=["2330", "2454", "2881"], objective="max_sharpe")
```
- `objective`：`max_sharpe`（預設）｜`min_volatility`｜`efficient_risk`（另需 `target_volatility`，年化）｜`hrp`（階層風險parity）。
- 省略 `tickers` 時以 `portfolio_name` 既有持倉（≥2 支）最佳化。
- 判讀規則：權重僅為模型建議，須與 Step 0 可交易性檢查、基本面結論交叉核對；組合層分析不得反過來當成個股訊號來源。

## 輸出結構（固定模板）

```
一、結論摘要：趨勢（上升/下降/盤整）＋ 強弱（強/中/弱）＋ 一句話依據
二、關鍵價位表：
    | 型別 | 價位 | 來源工具 |
    | 支撐 | ... | technical_get_support_resistance |
    | 壓力 | ... | 同上 |
三、技術指標：RSI、MACD 各一句，註記超買超賣與交叉狀態。
四、量價確認：近 5–10 日量價關係一句＋背離與否。
五、相對強弱：vs 大盤、vs 同業各一句。
六、期貨疊加（或「無股票期貨」）：未沖銷趨勢＋大戶方向＋保證金註記。
七、風險警告：注意股/處置股/暫停/當沖限制（若無，寫「無」）。
八、與基本面交叉檢查：引用 bawan-stock-fundamental-analysis.md 結論或註明「未執行」；法人預估面可加 `get_analyst_consensus(symbol="代號")`（Yahoo 第三方彙總目標價/評等/EPS，僅供參考、恆附來源標註）。
```

## 紀律（不可違反）

- 所有數字必須來自工具回傳；沒有資料寫「無此資料」，嚴格禁止編造。
- 趨勢判讀一律用還原價格；引用未還原價格時必須註記。
- 技術訊號只能作為確認與timing，不得單獨構成「建議買進」結論（方法論 1）。
- 上市／上櫃工具不可混用：上櫃股用 `otc_` 系列。
