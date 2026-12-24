# bawan 個股情緒分析 Playbook

> **用途**：從籌碼、資金流與行為訊號判斷單一股票的市場情緒：外資與 ETF 流向、融資融券（槓桿情緒）、鉅額交易（法人佈局）、內部人動向、過熱與風險警示、新聞事件。
> **讀者**：小型語言模型。照步驟呼叫工具，不要跳步、不要憑記憶編造資料。
> **引數與工具明細**：全部以 `bawan-mcp.md` 為準；本檔案只講分析流程與判讀規則。

## 分析方法論（來源）

1. **Positioning framework**（State Street Investor Sentiment、BofA Bull & Bear 統計方法論）：情緒指標看「極端＋反向」；極端樂觀（槓桿高、融資暴增）與極端悲觀（避險高、量能枯竭）都是反轉候選，但須多支柱互證。
2. **內部人交易是知情訊號**（Lakonishok & Lee 2001, "Are Insider Trades Informative?"，Journal of Finance）：內部人買進後超額報酬顯著為正；內部人賣出解讀需保守（賣出原因多，不必然看空）。
3. **短單與融資是情緒與脆弱度指標**（學術實證：short interest 與後市報酬負相關、margin debt 迴圈文獻）：融資增＋股價漲＝槓桿追多（脆弱）；券資增＋股價跌＝避險或放空（可能的反向材料）。
4. **鉅額交易＝法人佈局訊號**（block trade 學術文獻：Innes 1990 等）：鉅額買賣的相對價格（溢價／折價）與次日走勢有統計關聯；折價鉅額出清＝機構退場壓力。
5. **外資持股是臺股主要外資流向代理**（市場結構研究通則）：外資連買或連賣具慣性，且與法人期貨部位互證。
6. **注意／處置／當沖目標＝過熱警示**（交易所風險管理機制）：被列注意、處置、當沖目標代表短期投機過熱，回檔風險升高，屬風險訊號而非買入訊號。

## 分析流程

### Step 1 籌碼與法人流向

```text
get_foreign_holdings(stock_no="股票代號")        # 上市：外資持股變動
get_otc_foreign_holdings(stock_no="股票代號")    # 上櫃：外資持股變動
get_shareholding_distribution(code="股票代號")   # 股權分散（週）
get_etf_holdings(code="股票代號")                # ETF 持股（被動資金）
```
判讀規則：
- 外資近 5–20 日方向一致性比單日數字重要；連買＋股價漲＝健康，連買＋股價疲＝吸收賣壓。
- 股權分散（散戶佔比上升）＝籌碼浮動，波動易加劇。
- ETF 持股增加＝被動資金進駐（通常與指數權重事件連動）。

### Step 2 槓桿情緒：融資融券

```text
get_margin_balance(stock_no="股票代號")                  # 上市：融資融券餘額
get_otc_margin_balance(stock_no="股票代號")              # 上櫃：融資融券餘額
get_short_sale_lending_balance_history(date="YYYYMMDD", stock_no="股票代號")  # 券資餘額歷史
get_short_sale_lending_trades_history(date="YYYYMMDD", stock_no="股票代號")   # 當日券資明細
get_daily_securities_lending_volume()                    # 每日有價證券出借量
```
判讀規則：
- 融資餘額快速增加＋股價大漲＝散戶槓桿追多（方法論 3，脆弱度上升）。
- 券資餘額上升＝放空或避險壓力；已達無母券上限＝補券行情潛在（軋空條件）。
- 券資比（券餘額／資餘額）異常偏高＝空方擁擠，反轉時回補動能強。

### Step 3 法人佈局：鉅額交易

```text
get_block_trades_detail(stock_no="股票代號")   # 個股鉅額明細
get_block_trades_monthly()                     # 月度鉅額統計
get_block_trades_yearly()                      # 年度鉅額統計
```
判讀規則（方法論 4）：
- 溢價鉅額＝機構急於進場（正面）；折價鉅額＝機構出清（負面）。
- 單日巨額折價＋隔日破底＝退出壓力，列入風險。

### Step 4 知情資金：內部人

```text
get_company_insider_holding_changes(code="股票代號")               # 董監持股變化（只列異動）
get_company_daily_insider_trades_preannounced(code="股票代號")     # 內部人預先申請交易
get_company_daily_insider_trades_untransferred(code="股票代號")    # 內部人未過戶交易
get_company_major_shareholders(code="股票代號")                    # 主要股東
```
判讀規則（方法論 2）：
- 董監大額買進（尤其多人同時）＝最強正面訊號之一。
- 董監賣出＝中性偏負，須查是否有個人因素；不單獨構成看空。
- 內部人近 3 個月零異動＝無資訊，不解讀。

### Step 5 過熱與風險警示

```text
get_today_notice_stocks()                    # 今日注意股票
get_market_disposal_stocks()                 # 上市處置股票
get_otc_disposal_stocks(stock_no="股票代號") # 上櫃處置股票（個股查詢）
get_abnormal_accumulated_notice_stocks()     # 堆積異常注意股票
get_daily_day_trading_targets(date="YYYYMMDD")  # 當沖目標
get_margin_loan_restrictions_announcement()  # 融資限制公告
get_suspended_trading_stocks()               # 停止交易
get_suspended_listed_companies()             # 停止上市
get_suspended_day_trading_history()          # 停止當沖歷史
```
判讀規則（方法論 6）：
- 命中任一清單＝短期過熱或重大事件，報告列為「高波動警告」；處置股＝降標記。
- 當沖目標＝投機資金密集，短線波動大，不建議以中線邏輯解讀。
- 全數未命中＝寫「無過熱警訊」。

### Step 6 新聞與事件面

```text
get_company_major_news(code="股票代號")   # 重大訊息
get_twse_news(start_date="YYYYMMDD", end_date="YYYYMMDD")  # 市場新聞
get_investor_conferences(year="YYYY", code="股票代號")     # 法說會
```
判讀規則：
- 重大訊息區分「獲利／訂單／併購」（正面）與「訴訟／減資／內部人違規」（負面）。
- 法說會日期接近＝訊息面不確定性升高（事件前降權）。

## 輸出結構（固定模板）

```
一、情緒總評：偏多 / 中性偏多 / 中立 / 偏空 / 極端（反向警示）＋信心。
二、籌碼與外資：外資近 5–20 日方向＋股權分散趨勢＋ETF 持股變化。
三、槓桿情緒：融資增減、券資水位、軋空或追多判定。
四、法人佈局：鉅額交易方向與相對價格（溢／折價）。
五、內部人：董監異動摘要（無異動寫「無」）。
六、過熱警訊：注意／處置／當沖／違禁清單命中情形（若無寫「未發現」）。
七、新聞事件：重大訊息分類＋法說會日曆。
八、結論：情緒方向＋與技術面（bawan-stock-analysis.md）、基本面
    （bawan-stock-fundamental-analysis.md）的互證或矛盾＋一句風險提示。
```

## 紀律（不可違反）

- 所有數字必須來自工具回傳；工具沒有給的寫「無此資料」，嚴格禁止編造。
- 內部人賣出不得單獨解讀為看空（方法論 2）；任何單一支柱不得單獨構成結論，至少兩支柱互證。
- 注意／處置清單是風險警示，嚴停用來當買入推薦。
- 上櫃個股：外資持股、處置清單用 OTC 專用工具，與上市工具不可混用。
- 每個論點附來源工具與日期；日期格式一律 YYYYMMDD。
