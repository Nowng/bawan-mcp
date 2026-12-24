# bawan 選擇權與期貨分析 Playbook

> **用途**：以臺指選擇權（TXO）為主的指數衍生品分析：情緒（PCR）、部位（大額交易人、三大法人）、履約價結構、規避壓力與結算事件；並涵蓋個股股票期貨疊加。
> **重要限制**：本伺服器**沒有個股選擇權**。期交所選擇權商品為指數型（TXO 臺指、TEO 電子、TFO 金融等）。個股方向性部位以**股票期貨**替代（Step 7）。
> **讀者**：小型語言模型。照步驟呼叫工具，不要跳步、不要憑記憶編造資料。
> **引數與工具明細**：全部以 `bawan-mcp.md` 為準。

## 分析方法論（來源）

1. **PCR 情緒分類**（CBOE 市場統計方法論）：Put/Call Ratio 以未沖銷量（OI-based）與成交量（volume-based）兩種口徑；重點是與自身近期區間比較判讀恐慌／自滿，不用外來固定閾值。
2. **未沖銷量與成交量的區別**（IBKR 教育檔案、Schaeffer's SOIR 方法論）：OI＝未平倉存量（部位承諾），成交量＝當日活動量；分析部位方向看 OI，分析當日情緒看量。
3. **部位框架**（State Street Investor Sentiment / positioning framework）：情緒極端＋極端部位＝反轉風險最大；大戶與法人淨部位是最可靠的資金流指標之一。
4. **最大痛點（Max Pain）概念**（選擇權市場通用 heuristics）：未沖銷量最集中的履約價，結算時對造市方最有利；僅作參考座標，不作預測保證。
5. **結算日效應**（期交所結算規程）：TXO 結算日為結算月份第三個星期三；結算前後波幅與部位調整加劇。

## 分析流程

### Step 1 市場情緒：PCR

```text
get_put_call_ratio()                        # 預設近 30 天，含逐日 PCR
get_put_call_ratio(start_date="YYYYMMDD", end_date="YYYYMMDD")  # 自訂區間
```
判讀規則：
- 用回傳區間自身比較：PCR 位於區間高點或低點＝情緒極端（高＝恐慌、低＝自滿）。
- 極端＝逆向參考（方法論 3），須與其他支柱（Step 2–6）互證，不單獨構成結論。

### Step 2 履約價結構與最大痛點

```text
get_daily_options_market_report(contract="TXO")                     # 最新日各履約價行情
get_daily_options_market_report(contract="TXO", contract_month="YYYYMM")  # 指定月份
```
判讀規則：
- 找出未沖銷量最大的履約價（上下各一組）＝市場焦點區間；接近現貨指數時具「磁吸」參考價值。
- 下方履約價 OI 明顯厚＝避險需求強（Protective put 多）。
- 區間最長 1 個月；要完整月份資料用 contract_month。

### Step 3 大額交易人選擇權部位

```text
get_large_traders_options_oi(contract="TXO")                     # 前五大/前十大多空未沖銷
get_large_traders_options_oi(contract="TXO", call_put="call", start_date="...", end_date="...")
```
判讀規則：
- 大戶淨買call增加＝偏多佈局；淨買put增加＝避險或偏空。
- 回溯區間最長 92 天；用多日變化判讀方向，不用單日噪訊。

### Step 4 三大法人選擇權動向

```text
get_institutional_traders_by_options(contract="TXO")               # 外資/投信/自營 期權合計
get_futures_institutional()                                        # 三大法人期貨＋選擇權分計（全契約）
```
判讀規則：
- 外資選擇權淨部位方向是臺指期現貨的主要領先變數之一；自營商多為規避與當沖，單解讀易誤判，須與外資合看。
- get_futures_institutional 回傳全契約，從中擷取 TX／TXO 相關列。

### Step 5 規避（Delta）壓力

```text
get_options_delta(contract="TXO", contract_month="YYYYMM")   # 各履約價 Delta
```
判讀規則：
- 市場整體 delta 方向偏移時，造市方規避交易會加強對期貨的反向操作；delta 極端集中於某履約價帶＝該帶位在結算前具引力／推力。
- 此為進階解讀，小型模型僅做方向性描述，不給精確價位預測。

### Step 6 未沖銷量變化

```text
get_options_oi_change()    # TXO 每日未沖銷量增減（今日 vs 前一交易日，無引數）
```
判讀規則：OI 大增＋指數漲＝新多進場；OI 大增＋指數跌＝新空進場；OI 大減＝結算前平倉或部位反轉。

### Step 7 個股疊加：股票期貨（個股「選擇權」的替代）

```text
get_daily_futures_market_report(contract="股票代號")   # 該股所有股票期貨契約
get_stock_futures_margin(stock_code="股票代號")        # 保證金率
get_large_traders_futures_oi(contract="期貨契約名")    # 大額交易人期貨未沖銷（若可）
```
判讀規則：
- 回傳「沒有股票期貨」＝該股無期貨，如實說明，不得用其他契約冒充。
- 個股期貨 OI 與成交量變化＋股價方向＝該股資金流代理變數；搭配 `bawan-stock-sentiment-analysis.md` 的籌碼面互證。

### Step 8 結算與事件日曆

```text
get_market_holiday_schedule()   # 休市與結算相關日曆
```
判讀規則：
- TXO 結算日＝結算月份第三個星期三（方法論 5）；結算週波動加劇屬常態，報告須標註「結算週」效應。
- 重大事件（FOMC、財報週、選舉）前後情緒指標解讀降權。

## 輸出結構（固定模板）

```
一、情緒判斷：PCR 位置（區間高低百分位）＋極端與否＋一句話。
二、履約價結構：最大 OI 履約價（上下兩組）＋避險需求描述。
三、部位分析：大額交易人淨方向＋三大法人（外資Lead）淨方向，多日趨勢。
四、規避壓力：delta 描述（方向性，不給精確預測）。
五、OI 變化：今日增減＋與價格方向的組合解讀。
六、個股期貨疊加（若使用者問個股）：OI／量變化＋保證金註記；或「無股票期貨」。
七、事件日曆：最近結算日、休市、重大事件。
八、結論：短線偏多/偏空/中立＋信心＋逆向警告（若情緒極端）。
```

## 紀律（不可違反）

- 所有數字必須來自工具回傳；沒有資料寫「無此資料」，嚴格禁止編造。
- 嚴禁聲稱提供個股選擇權分析；個股一律走股票期貨替代並如實說明。
- Max Pain、磁吸效應一律標註「參考 heuristics」，不得寫成預測。
- 回溯區間限制（期權行情 ≤1 個月、法人期權 ≤92 天、大額交易人 ≤1 個月）不可突破；需要更長區間就分次呼叫再合併。
- 選擇權為高槓桿商品，報告尾端固定加風險提示一句。
