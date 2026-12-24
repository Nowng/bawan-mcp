# bawan 規格書設計檔案（Design Doc）

> 日期：2026-12-12
> 狀態：**已核准（2026-12-12）**——使用者拍板三項決定（粒度 A、4 階段全完成一次 review、grounding 政策 (b)），已記入 §2.3/§8/§10。下一步：writing-plans → authoring。
> 目的：定義 **bawan** 全新 wagui spec store 的「產出藍圖」——store 結構、id 名稱空間、規格節點格式、provenance 引用方式、分階段產出順序、審查工作流。
> 相關檔案：`bawan/FEATURE-MAP.md`（功能分類與 7 項決策記錄，本檔案的功能範圍以其為準）。

---

## 1. 意圖與背景（Intent）

**bawan** 是一個對應「臺灣上市、上櫃、期貨、選擇權」商品的全新專案。它沒有既有程式碼，是**綠地（greenfield）規格先行**：先把規格寫清楚，之後才實作。

bawan 的規格由兩個既有 spec store 整併改寫而成：

- **twsemcp**（`.wagui/stores/twsemcp`，原始碼 `TWSEMCPServer/`）——**優先參照物件**。涵蓋 TW 官方資料源（TWSE/TPEx/MOPS/TAIFEX/CBC）、衍生品、三大法人籌碼面、TW 特有工具、TW domain prompts。
- **maverick**（`.wagui/stores/maverick`，原始碼 `maverick-mcp/`）——**市場agnostic功能補強**。提供回測引擎、投資組合、技術分析（ADX/ATR/解讀）、rubric 選股、儲存基礎、agent 評測。

原則：**功能重疊處以 twsemcp 為準**；maverick 的市場agnostic功能在適配 TW 資料源後採用。完整分類與取捨見 `FEATURE-MAP.md`。

---

## 2. 範圍（Scope）

### 2.1 納入（IN）

bawan 規格書涵蓋 `FEATURE-MAP.md` 全部功能域：

| 域 | 內容 | 主要來源 |
|----|------|---------|
| 平臺骨架 | symbol 名稱空間、工具註冊、server 組裝、HTTP 韌性、DB/快取、LLM/遙測 | twsemcp 優先＋maverick 補強（I1–I6） |
| 市場資料層 | OHLCV、即時報價、指數、基本面、總經、ETF、行事曆、新聞 provider | twsemcp（A1–A7）＋maverick H1 新聞來源 |
| 衍生品 | 期貨/選擇權日報、機構部位、選擇權分析、保證金、日內行情 | twsemcp 全部（B1–B6） |
| 籌碼面 | 三大法人、外陸資、融資融券、內部人、鉅額/零股/當沖 | twsemcp 全部（C） |
| 技術分析 | SMA/EMA/MACD/RSI/Bollinger/KD＋ADX/ATR＋解讀標籤 | twsemcp＋maverick（D） |
| 選股篩選 | **兩套並行**：估值篩選＋rubric 動能篩選，**拆兩支獨立 API** | twsemcp＋maverick（E） |
| 回測/策略 | 引擎、績效指標、策略目錄、引數最佳化、walk-forward、Monte Carlo、結果分析、NL 解析、ML 策略群 | maverick 全部 F1–F9 |
| 投資組合 | 持倉帳本、交易日誌、自選股、風控、組合分析 | maverick G1–G6 |
| 研究/情緒 | 自建臺股情緒指數（H2）、LLM 綜合報告合成（H3） | 自建（maverick 架構保留、來源替換） |
| 工作流 prompts | TW domain 分析 prompt 模板 | twsemcp（J） |
| evals | agent 評測介面（bawan 自帶） | maverick 架構＋bawan 自定義介面（I7） |

### 2.2 不納入（OUT）

- **美股/全球資料**（FEATURE-MAP A8：yfinance、Finviz movers、VIX）——不在 bawan 網域。
- **開發工具**（I8：`check-docs-catalog`、`discover-tool-modules`、打包指令碼）——非產品規格。
- **底層技術管線的逐支節點**——見 2.3 粒度取捨。

### 2.3 粒度取捨（**關鍵決策，請使用者確認**）

原始 store 的節點數遠大於「功能數」：twsemcp requirements 906 支（含大量技術管線/資料源端點）、maverick requirements 1834 支。但 `FEATURE-MAP.md` 歸納出的「功能規格」為 twsemcp 272 / maverick 468。bawan 規格書的粒度有兩個選項：

| 選項 | 說明 | 規模估計 | 優點 | 缺點 |
|------|------|---------|------|------|
| **A. 功能級（建議）** | 每個 bawan **功能**一支 EARS 規格（如「bawan 應提供還原調整之歷史 OHLCV」），provenance 追溯到相關舊節點＋原始碼檔 | **約 200–280 支** | 是一份可讀、可逐頁 review 的「規格書」；altitude 正確；完整涵蓋所有功能域 | 非 1:1 對應舊節點（但以 provenance 保留追溯） |
| B. 全節點整併 | 每支舊功能規格都改寫出一支 bawan 對應節點 | 約 570–800 支 | 與舊 store 1:1、無遺漏 | 肥大、難 review、混入大量實作管線細節，不像「規格書」 |

**建議選 A**：以功能級altitude寫「全新的完整規格書」，每支規格的 `sources` 引用舊原始碼檔（可透過 verify_citations）、內文標註「derives from twsemcp.&lt;id&gt; / maverick.&lt;id&gt;」保留追溯。這樣既是「完整」（涵蓋 FEATURE-MAP 全部功能域），又是「規格書」（可讀、可 review），而非舊節點的複本。

> 若使用者要 B（1:1 全節點），規模與工作量會大幅上升，且 review 負擔重——請明示。

---

## 3. 約束（Constraints）

1. **綠地**：bawan 尚無程式碼，規格先於實作。`sources` 不引用 bawan 碼（不存在），改引用 **twsemcp/maverick 舊原始碼檔**（provenance grounding，見 §6）。
2. **provenance grounding（已核准，m01023）**：每支 bawan 規格引用其 derives 自的舊 store 來源，使 store 可追溯、可驗證；bawan 自己的程式碼引用留待實作階段補上。
3. **id 字首**：`bawan.*`（`banwan` 為筆誤，已二次確認）。**MCP tool 字首 `bw_`**。
4. **ticker/符號**：沿用 twsemcp 原有設計（5 位股票代號＋既有期貨/選擇權契約格式）。
5. **生命週期**（依 wagui 工具原始碼校正）：實際狀態為 `generated / under_review / confirmed / superseded / deleted / unknown`（**無** mined/verified）；綠地 authored 節點**直接建於 `under_review`**（create 無 gate，gate 只在狀態變更與 confirm）；`reject → unknown` 為重做池。
6. **功能重疊以 twsemcp 優先**（FEATURE-MAP 原則）。
7. **來源檔實際存在**：`TWSEMCPServer/` 與 `maverick-mcp/` 都在 repo 內，provenance 引用可解析、digest 可比對。

---

## 4. 方案取捨（Approaches considered）

| 議題 | 候選方案 | 決定 | 理由 |
|------|---------|------|------|
| 規格形式 | (a) 全新完整規格書 (b) 增量/適配層引用原 store | **(a) 全新完整**（使用者 m01016 選） | bawan 是獨立新專案，應有自足規格 |
| 粒度 | (A) 功能級 (B) 全節點 1:1 | **(A) 功能級（建議，待確認）** | 可讀規格書；見 §2.3 |
| Grounding | (a) 引用舊 store 來源 (b) 無引用純設計 | **(a) 引用舊來源**（使用者 m01023 核准） | 使 verify_citations 能作用、保留追溯 |
| 選股介面 | 單一 API vs 兩支 | **兩支獨立 API**（估值／動能） | 使用者決策 #3 |
| H2/H3 來源 | 外部 API vs 自建 | **自建**（決策 #7） | 無臺股專屬外部 API；bawan 自有原料＋LLM |

---

## 5. Store 結構與 id 名稱空間

### 5.1 Store 位置與版面（沿用既有慣例）

```
stock/../../../.wagui/stores/bawan/
├── specs/
│   ├── requirements/     # type: requirement / constraint（WHAT，EARS）
│   ├── design/           # type: design-decision（HOW：架構、介面、名稱空間）
│   ├── impl/             # type: impl-note（綠地階段先留空，實作時補）
│   ├── tests/            # type: test-case（綠地階段先留空）
│   └── _meta/
│       └── events.jsonl  # 審計日誌（store 工具自動維護）
└── （每支節點一個 .md，檔名 = id 的 . → -）
```

### 5.2 id 名稱空間（module tree）

id 格式：`bawan.<domain>.<feature>[.<aspect>]`，domain 對應 bawan 目標架構（非舊碼路徑）：

| domain 字首 | 涵蓋 |
|------------|------|
| `bawan.platform.*` | symbol 名稱空間、工具註冊、server 組裝、HTTP 韌性、DB/快取、LLM/遙測、格式化/分頁 |
| `bawan.marketdata.*` | OHLCV、即時報價、指數、基本面、總經、ETF、行事曆、新聞 provider |
| `bawan.derivatives.*` | TAIFEX 期貨/選擇權（日報、部位、分析、保證金、日內、統計） |
| `bawan.chips.*` | 三大法人、外陸資、融資融券、內部人、鉅額/零股/當沖 |
| `bawan.technical.*` | 指標（含 ADX/ATR）＋解讀分析 |
| `bawan.screening.*` | 估值篩選＋動能篩選（兩支 API） |
| `bawan.backtest.*` | 引擎、績效、策略、最佳化、walk-forward、Monte Carlo、分析、解析、ML |
| `bawan.portfolio.*` | 帳本、日記、自選股、風控、組合分析 |
| `bawan.research.*` | 自建情緒指數（H2）、綜合報告合成（H3） |
| `bawan.prompts.*` | TW domain 工作流 prompt 模板 |
| `bawan.evals.*` | agent 評測介面 |

範例 id：
- `bawan.platform.symbol-namespace.stock-format`
- `bawan.marketdata.ohlcv.adjusted-history`
- `bawan.derivatives.taifex.daily-market-report`
- `bawan.screening.value.api` ／ `bawan.screening.momentum.api`
- `bawan.backtest.engine.run`
- `bawan.research.sentiment.index`
- `bawan.evals.interface.judge`

### 5.3 跨切關注點用 design 節點

symbol 名稱空間、模組架構、資料適配層（TW OHLCV → 回測引擎，接點 `service.fetch-frame`）、兩支選股 API 契約、evals 介面——這些是「HOW」，放 `design/`，type: design-decision。

---

## 6. 規格節點格式（Spec node format）

### 6.1 YAML frontmatter schema（沿用既有 store 觀測）

```yaml
---
id: bawan.<domain>.<feature>.<aspect>
type: requirement          # enum: requirement | design-decision | impl-note | test-case | constraint
ears: event                # event | unwanted | ubiquitous | state
status: under_review       # enum: generated | under_review | confirmed | superseded | deleted | unknown；authored 直接建於 under_review
nature: business           # business | technical | presentation
origin: explicit           # explicit（ authored ）
confidence: 0.9
title: <一句功能標題>
sources:                   # ← provenance grounding：引用舊原始碼檔
  - path: TWSEMCPServer/sources/twse/bfiauu.py   # 路徑解析見 6.3
    startLine: 52
    endLine: 82
    digest: sha256:...     # 直接沿用對應舊節點的 sources 區塊（同檔同 digest）
    certainty: static
edges: []
review:
  - { at: 2026-12-12, by: agent, action: create }
---

< EARS 內文字體；末行加追溯，例如：Derives from twsemcp.sources.twse.bfiauu.block-trades / maverick.backtesting.engine.run >
```

### 6.2 EARS 內文字體

沿用既有風格（英文 EARS 句＋TW 術語）：
- `event`：`WHEN <trigger>, THE <subject> SHALL <response>, ...`
- `ubiquitous`：`THE <subject> SHALL <constraint> AT ALL TIMES`
- `state`：`WHILE <state>, THE <subject> SHALL <behavior>`
- `unwanted`：`IF <unwanted condition>, THEN THE <subject> SHALL <handling>`

內文可附中文說明與「derives from」追溯行。

### 6.3 provenance 引用與路徑解析（已由 builder-check 對工具原始碼定案）

- `sources` 引用**實際存在的舊原始碼檔**，digest 直接沿用對應舊節點的 sources 區塊。builder-check 已重現 `computeDigest`（逐行 `trimEnd`、`join("\n")`、sha256）並抽樣驗證舊節點 digest 與現行檔案相符。
- **路徑解析（定案）**：`sourceRoot` 是 in-memory、預設為 store root；**每次 session 必須先 `wg_store_open` 帶明確 `sourceRoot=stock/`（repo root）**，path 用 repo 相對路徑（`TWSEMCPServer/...`、`maverick-mcp/...`）；**絕對路徑會被拒**。因 bawan 同時引用兩 repo，sourceRoot 必須是 stock/。
- **跨 store edges 會被硬拒**（upsert 對不在本 store 的 id 拋 `unknown edge target`）→ 不用 edges 做跨 store 追溯。
- **舊節點 id 追溯放「內文」與 review notes**，不放 frontmatter：未知 frontmatter 鍵（如 `derives-from`）會在 parse 時被**靜默剔除**（只 rewrite 11 個已知鍵：id/type/ears/status/nature/origin/confidence/title/sources/edges/review）。
- **漂移風險**：兩 repo 是活的——若某檔在該階段 authoring 前被改，confirm 會拋 `digest_mismatch`。故**每階段產出前需對舊 store 重新 re-verify**，並對漂移檔定 re-anchoring 政策（重算 digest 或改引用）。

### 6.4 生命週期與狀態（依工具原始碼校正）

- 實際狀態 enum：`generated / under_review / confirmed / superseded / deleted / unknown`（**無** mined/verified）。綠地 authored 節點**直接建於 `under_review`**（create 無 gate）→ 直接進 review 池給使用者審。
- **confirm 門檻**：review_submit confirm 要求**所有** cited sources 存在且 digest 相符（任一不透過即拒）；**零 sources 也拒**。因 provenance 引用舊碼檔（存在），bawan 節點能合法透過 confirm。
- **格式 strictness**：store load 對**任一 malformed 檔拋錯、會拖垮整個 store 的所有工具**→ 優先用 `spec_upsert` 工具產出（讓工具組裝合法 frontmatter），避免手寫 .md 出錯；只用 11 個已知鍵、正確 enum 值。

---

## 7. 分階段產出計畫（Phasing，依使用者指定順序 ①→②→③→④）

| 階段 | 內容 | 對應域 | 關鍵產出 |
|------|------|--------|---------|
| **① 平臺骨架＋symbol 名稱空間** | 工具註冊框架、server 組裝、HTTP 韌性、ticker/符號格式、id 名稱空間定案、probe 探測 | I1–I3、I6、symbol namespace、module tree | `bawan.platform.*` requirement＋design；symbol 名稱空間 design；probe 規格＋路徑定案 |
| **② 核心資料層** | 市場資料、衍生品、籌碼面、技術分析、TW 特有工具、新聞 provider | A、B、C、D、K、H1 | `bawan.marketdata/derivatives/chips/technical.*`；H1 新聞 provider design |
| **③ 回測/組合** | 回測引擎＋策略＋最佳化＋WF＋MC＋分析＋NL解析＋ML、投資組合、選股（兩套）、DB/快取、prompts | F、G、E、I4、J | `bawan.backtest/portfolio/screening.*`；`bawan.platform.db/cache.*`；`bawan.prompts.*`；資料適配層 design（fetch-frame 接點） |
| **④ 自建 H2/H3＋evals** | 自建臺股情緒指數、LLM 綜合報告合成、evals 介面、兩支選股 API 契約定案 | H2、H3、I7、E-API | `bawan.research.*`、`bawan.evals.*`、`bawan.screening.*.api` design |

每階段產出後可 `export_dossier` 渲染供 review（見 §8）。

---

## 8. 審查工作流（Review workflow）

- **產出工具**：用 wagui spec 工具（`spec_upsert`，開 store 於 bawan root、`sourceRoot=stock/`），讓生命週期／審計／驗證由 store 機制處理，並避免手寫 .md 造成 malformed 檔拖垮 store。
- **review 載體**：`export_dossier`（storeRoot=bawan）渲染成 markdown modules（`dossier/`）＋自包含 HTML（`index.html`）——這就是使用者要 review 的「完整規格書」。
- **review 節奏（已定案）**：**4 階段全部完成後一次 review**（非逐階段）。所有節點先建於 `under_review`，全部 authoring 完成後渲染一份完整 dossier 交付使用者；**confirm 由使用者人工 adjudicate**（沿襲舊 store precedent），agent 不自動 confirm。fidelity 抽查在交付前由 builder 先做一輪（verify_citations 全過＋抽樣內文比對）作前置品質關卡。
- **fidelity 抽查**：沿用 wg-spec 的 fidelity spot-check（verify_citations 全過＋抽樣比對內文與原始碼）。

---

## 9. 規模與工作量（Scale & effort）

- 選項 A（功能級，建議）：約 **200–280 支** requirement/design 節點，跨 4 階段。
- 選項 B（全節點 1:1）：約 **570–800 支**——工作量與 review 負擔大幅上升。
- 每階段規模（選項 A 粗估）：① ~30–40、② ~70–90、③ ~70–90、④ ~30–40。
- 產出方式：可委派 worker 平行 authoring（各階段內按域分工），主會話統一路徑/格式/provenance 慣例與 ingest。

---

## 10. 決定紀錄（Decisions — 已由使用者拍板，2026-12-12）

1. **粒度 → A（功能級）**：每個 bawan 功能一支 EARS 規格，provenance 追溯舊碼＋舊節點，約 **200–280 支**。不做 B（全節點 1:1，~570–800）。
2. **review 節奏 → 4 階段全完成一次 review**：非逐階段 checkpoint。全部節點建於 `under_review`，完成後一份完整 dossier 交付；**confirm 由使用者人工 adjudicate**（agent 不自動 confirm）；builder 交付前先做 fidelity 抽查＋verify_citations 全過作前置關卡。
3. **grounding 政策 → (b)**：對自建功能（H2 情緒指數、H3 綜合報告、bawan 自定義 evals 介面），先在 repo（`bawan/docs/contracts/`）建立**可引用的 API-contract 產物**（具名、穩定、可被 digest 引用），讓每支節點都有真 grounding、全部可 confirm。不使用 (a)（弱語意引用）也不使用 (c)（永久 under_review）。

**builder（我）可自決、不擋路**（已由 builder-check 對工具原始碼定案，見 §6.3/§6.4）：
- ~~verify_citations 路徑字首~~ → sourceRoot=stock/＋repo 相對路徑，每 session 明確帶 sourceRoot。
- ~~authored 初始狀態~~ → 直接 under_review（無 mined/verified）。
- ~~spec 工具 vs 手寫 .md~~ → 用 spec_upsert（malformed 檔會拖垮 store）。
- 各域內部更細的 id 切分。

---

## 11. 下一步（design 已核准）

1. ~~呼叫 superpowers:writing-plans~~ → **進行中**：產出 authoring 計劃。
2. 開 bawan store（`wg_store_open` root=bawan、sourceRoot=stock/）、建 API-contract 產物（決策 3(b)）。
3. 按 ①→②→③→④ 委派 worker authoring（粒度 A），主會話 ingest＋驗證（每階段 re-verify 舊 store digest、re-anchoring 漂移檔）＋ fidelity 抽查。
4. 全部完成後 `export_dossier` 渲染完整規格書，交付使用者一次 review（使用者人工 adjudicate confirm）。