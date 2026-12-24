# bawan 個股基本面分析 Playbook

> **用途**：分析單一股票的基本面：業務與產業、成長性、獲利能力、財務結構、估值、股利與治理風險，產出結構化的基本面報告。
> **讀者**：小型語言模型。照步驟呼叫工具，不要跳步、不要憑記憶編造資料。
> **引數與工具明細**：全部以 `bawan-mcp.md` 為準；本檔案只講分析流程與判讀規則。

## 分析方法論（來源）

1. **報告結構**（CFA Institute Research Challenge  equity research 模板；M&I / WallStreetPrep 研究報告大綱）：投資觀點 → 公司與產業 → 財務分析（成長、獲利、現金流、資本結構）→ 估值 → 風險。報告必須有明確立場（審慎看多／中立／審慎看空）與理由。
2. **公司分析的本質**（AnalystPrep / CFA 課程要領）：公司分析＝對「未來財務結果」形成並論證觀點；所有歷史資料都要導向對將來的判斷，不是數字羅列。
3. **盈餘品質**（學術審計與財務分析通則）：淨利必須與 Operating Cash Flow 互證；應收與存貨相對營收異常膨脹＝盈餘品質警訊。
4. **相對估值**（sell-side 實務）：P/E、P/B 與同業中位數、自身歷史區間比較，不用絕對閾值。
5. **月營收領先性**（公開資訊觀測站申報規定）：月營收於每月 10 日前申報，早於季報（約 25 天後），是短線最早的基本面訊號。

## 分析流程

### Step 1 公司概貌

```text
get_company_profile(code="代號")            # 基本資料：產業、資本額、地址
get_public_company_profile(code="代號")     # 公開發行公司概況
get_company_governance_info(code="代號")    # 治理資訊
```
判讀：先用一句話講清楚「這家公司做什麼、屬什麼產業」，這決定後面同業比較的基準。

### Step 2 成長性：月營收（最早訊號）

```text
get_company_monthly_revenue(code="代號", start_month="24個月前YYYYMM", end_month="本月YYYYMM")
```
判讀規則：
- 計算近 3、6、12 個月的 YoY（年增率）與 MoM（月增率）方向。
- 營收高成長但股價未反映＝潛在催化劑；營收轉負成長＝第一警訊。

### Step 3 成長性與獲利：季報

```text
get_company_income_statement(code="代號")                      # 最新一季綜合損益表
get_company_income_statement(code="代號", year="前一年", season=N)  # 回溯 4–8 季
get_company_profitability_analysis(code="代號")                # 營益分析（部門／產品別）
get_company_profitability_analysis_summary()                     # 摘要（全體公司營益排行；以 order_by/order_direction/limit 調整，無個股篩選引數）
get_company_eps_statistics(code="代號")                        # 各產業 EPS 統計
```
判讀規則：
- 至少看 4 季：營收、毛利、 營業利益、EPS 的趨勢方向。
- 毛利率與營益率變化比成長率更重要（產品組合變化）。
- EPS 與同業統計比較，判斷相對位置。

### Step 4 財務結構與現金流

```text
get_company_balance_sheet(code="代號")        # 資產負債表
get_company_cash_flow_statement(code="代號")  # 現金流量表
get_company_lending_and_guarantees(code="代號")  # 背書保證與資金貸與
```
判讀規則：
- 負債比、流動比是否惡化；短債佔比過高＝流動性風險。
- **盈餘品質**（方法論 3）：近 4 季 Operating CF 合計 vs 稅後淨利合計；OCF 長期低於淨利＝警訊。
- 背書保證與資金貸與餘額異常增大＝關係人風險，須在報告列為風險項。

### Step 5 估值（相對）

```text
get_stock_valuation_ratios(stock_no="代號")   # P/E、P/B、殖利率
get_industry_peers(code="代號")               # 同業對比
```
判讀規則（方法論 4）：與同業中位數比較給出「便宜／合理／昂貴」Relative 判斷；成長股可用 PEG 概念（P/E 相對成長率）但須註明為簡化判斷。

### Step 6 股東報酬：股利

```text
get_company_dividend(code="代號")                 # 股利政策與歷史
get_dividend_rights_schedule(code="代號")         # 除權除息預告
```
判讀規則：連續性（連 N 年配息）與穩定性（配息率波動）；除息日接近時會影響短線價格與買盤。

### Step 7 治理與紅旗檢查（red flags）

```text
get_company_information_disclosure_violations(code="代號")  # 違反資訊申報
get_company_sec_regulatory_penalties(code="代號")           # 主管機關監管罰則
get_company_anticompetitive_litigation(code="代號")         # 公平交易（反托拉斯）訴訟
get_company_insider_holding_changes(code="代號")            # 內部人持股異動
get_company_major_shareholders(code="代號")                 # 主要股東
get_company_daily_insider_trades_preannounced(code="代號")  # 內部人預先交易
get_company_daily_insider_trades_untransferred(code="代號") # 內部人未過戶
```
判讀規則：任一違規、訴訟、內部人大額賣出＝紅旗，列為風險並降低信心。董監買進＝正面訊號。

### Step 8 催化劑與事件

```text
get_company_major_news(code="代號")     # 重大訊息
get_investor_conferences()              # 投資人說明會（若存在）
get_company_shareholder_meeting_dates(name="公司名稱")  # 股東會日期（引數為公司名稱關鍵字，非代號）
```

## 輸出結構（固定模板，依 CFA Research Challenge 大綱）

```
一、投資觀點：審慎看多 / 中立 / 審慎看空 ＋ 三句以內理由 ＋ 信心（高/中/低）
二、公司與產業：一句話業務＋產業位置。
三、成長分析：月營收 YoY/MoM 趨勢＋季報營收趨勢（近 4 季數字表）。
四、獲利與盈餘品質：毛利率/營益率趨勢＋OCF vs 淨利互證結果。
五、財務結構：負債比、流動性、背書保證風險。
六、估值：P/E、P/B vs 同業，相對判斷＋一句理由。
七、股東報酬：配息連續性、殖利率、除息日曆。
八、紅旗與風險：違規／訴訟/內部人賣出/財務異常（若無，寫「未發現」）。
九、催化劑：法說會、股東會、月營收公佈日。
```

## 紀律（不可違反）

- 所有數字必須來自工具回傳；工具沒有給的數字（如分析師目標價）寫「無此資料」，嚴格禁止編造。
- 每個論點都要附來源工具與期別（某年某季）。
- 估值判斷必須有參照（同業或自身歷史），不給孤立閾值結論。
- 上櫃公司：財報三表等工具若僅限上市，先呼叫確認，無資料則註明限制。
- 本 playbook 產出「基本面觀點」；技術面結論引用 `bawan-stock-analysis.md`，情緒面引用 `bawan-stock-sentiment-analysis.md`，不在此重覆。
