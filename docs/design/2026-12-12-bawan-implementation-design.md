# bawan 實作設計（Implementation Design）

- 狀態：**draft — 待 builder-check + 使用者核准**（HARD-GATE：未核准前不寫任何程式碼／不建 scaffold／不裝依賴）
- 日期：2026-12-12
- 依據：`bawan` spec store（223 支已 confirmed 節點）＋ 兩個參考實作（`TWSEMCPServer/`、`maverick-mcp/`）
- 上游檔案：`../../../docs/design/2026-12-12-bawan-spec-design.md`（講**規格 store 結構**，非 app 實作）；本檔案只補「規格 → 可跑程式」的實作橋樑，**不重新推導規格**。

---

## 1. 意圖與目標（Intent & Goals）

把 bawan 做成一個**可執行的臺股 Focus MCP server**，實作 223 支已確認規格：

- 一個 FastMCP server，工具名稱空間 `mcp__bawan__*`（provenance 已把 `mcp__maverick__` recast 成 `mcp__bawan__`）。
- **每一支實作行為都可追溯到大約對應的 confirmed spec 節點**（id `bawan.<domain>.<feature>`）。
- 全程 TDD（pytest）；逐階段（user 選 **(a)**）建造，每階段有 green-or-blocked 關卡。
- 自建特徵（H2 情緒指數、H3 綜合報告合成、bawan 自訂 evals 介面）照 spec 的 contract 實作。

## 2. 非目標（Non-goals）

- **A8（美股）、I8（dev tooling）不做**——FEATURE-MAP 已排除。
- **per-phase 關卡不打 live API**——只用 canned payloads；live adapter 屬 integration、另一道門、可選。
- **不自動 confirm 規格**——那是 review 流程（已完成，223/223 confirmed）。
- **不重寫規格**——spec 已定；本檔案不碰 store 內容（ except 把實作發現的規格問題寫回 `under_review` ）。

## 3. 約束（Constraints）

- **Python + FastMCP**，直接模型化兩個參考實作（語言、版面、測試設定沿用）。
- **階段順序 ①→②→③④**（spec §7）；**(a) 逐階段 checkpoint**。
- **greenfield 關卡**：wg-implement 預設用 oracle binary replay（sed 適用）；bawan 是綠地、**沒有 reference binary** → 關卡改成 **pytest（unit＋contract）＋ spec fidelity**（實作行為全部對得上 confirmed 節點）。
- **規格問題 → 寫回 store 標 `under_review`，絕不繞過**（wg-implement 紀律）。
- 參考版/工具鏈：`uv`、`pytest`、`ruff`（沿用 TWSEMCPServer/maverick-mcp 設定）。

## 4. 方法（Approach — 選定＋被否決）

| 決策 | 選定 | 被否決（理由） |
|------|------|----------------|
| 技術棧 | Python FastMCP server，模型化兩參考 | 換棧 → 失去與規格/參考的對照血緣 |
| 建造方式 | 從規格**新寫**，參考碼當指南 | 直接複製參考碼 → bawan 是新命名、TW Focus、含自建特徵，非 1:1 |
| 節奏 | **(a) 逐階段 checkpoint**（user 選） | 一口氣 ①→④ → ② 有 116 節點，不設檢查點難修正方向 |
| 關卡 | pytest unit＋contract＋fidelity（greenfield） | oracle binary replay → 綠地無 reference binary 可 replay |

## 5. 決定的 HOW（Decided HOW）

### 5.1 程式碼位置
- 新頂層目錄 **`bawan-mcp/`**（與 `TWSEMCPServer/`、`maverick-mcp/` 並列），**init 成自己的 git repo**（讓 wg-implement 的「commit run artifacts、gate evidence 可 diff」紀律成立；`stock/` 本身不是 repo）。
- 理由：mirror `maverick-mcp` 版面、保持 spec workspace（`bawan/`）乾淨、獨立 repo 便於 commit。

### 5.2 版面（mirror maverick 套件版面）
```
bawan-mcp/
  bawan/
    platform/      # symbol 名稱空間、tool 註冊、server 組裝、HTTP 韌性、格式化/分頁、LLM/遙測
    market_data/   # OHLCV、即時報價、指數、基本面、總經、ETF、行事曆
    derivatives/   # TAIFEX 期貨/選擇權
    chips/         # 三大法人、融資融券、內部人、鉅額/零股/當沖
    technical/     # 指標（含 ADX/ATR）＋解讀
    screening/     # 估值篩選＋動能篩選（兩支 API）
    backtesting/   # 引擎、績效、策略、最佳化、walk-forward、Monte Carlo、ML
    portfolio/     # 帳本、自選股、風控、組合分析
    research/      # 自建情緒指數（H2）、綜合報告合成（H3）
    prompts/       # TW domain 工作流 prompt 模板
    evals/         # agent 評測介面
    server/        # FastMCP 組裝、tool 暴露（mcp__bawan__*）
    sources/       # TW 資料來源適配層（抽象介面，供測試注入 canned）
  tests/
    unit/          # domain 邏輯，synthetic/canned 資料，不打 live API
    contract/      # tool schema/註冊/輸入驗證
  docs/contracts/  # （沿用 bawan/docs/contracts/ 的 API contract 產物）
  pyproject.toml   # uv；fastmcp、pytest、ruff
```

### 5.3 測試策略（greenfield 關卡）
- **unit**：domain 邏輯（指標、篩選、回測績效、情緒指數計算、法人統計）用 synthetic/canned 資料；**不打 live API**。
- **contract**：FastMCP tool 註冊、schema、輸入驗證、輸出形狀；用 canned payload。
- **資料來源層抽象化**：`sources/`  behind 介面 → 測試注入 canned response；live adapter（TWSE/TWSE 官方/FinMind/Anue/CMoney）是 integration、**不在 per-phase 關卡**。
- **fidelity**：每階段結束，實作行為全部對得上 confirmed spec 節點（用 `bawan/docs/node-inventory.md` + store 當 trace）。

### 5.4 階段 → 實作對應（粗分；細分任務留給 writing-plans）
| 實作階段 | spec 階段 | 域（節點數） | 產出 |
|---------|----------|-------------|------|
| **P1** | ① | platform＋symbol（20） | 可執行 server 骨架＋symbol 名稱空間＋tool 註冊框架＋HTTP 韌性 |
| **P2a** | ② | marketdata（66） | 核心市場資料層 |
| **P2b** | ② | derivatives（17） | TAIFEX 期貨/選擇權 |
| **P2c** | ② | chips（26） | 籌碼面 |
| **P2d** | ② | technical（7） | 技術指標＋解讀 |
| **P3a** | ③ | backtest（27） | 回測引擎＋策略＋最佳化＋WF＋MC＋ML＋資料適配層（`service.fetch-frame` 接點） |
| **P3b** | ③ | portfolio（13） | 投資組合 |
| **P3c** | ③ | screening（7） | 兩支選股 API |
| **P3d** | ③ | storage＋prompts（platform.db/cache＋prompts 11） | DB/快取＋prompt 模板 |
| **P4** | ④ | research（15）＋evals（8） | 自建情緒指數＋綜合報告合成＋evals 介面 |

> P2/P3 的 a/b/c/d 是 spec 大階段內的**子階段**（依域切），每個子階段仍是一個 green-or-blocked checkpoint；實際任務分解由 writing-plans 產出。

## 6. 留給 builder 自決（不擋路）
- 各域內部更細的 id 切分、模組內部結構、測試 fixture 細節、依賴精確版本。
- 參考碼當指南：實際函式簽名/演演算法以 spec 節點＋參考碼為準，衝突時以 **spec 為準**、並把衝突寫回 store `under_review`。

## 7. 關卡定義（per-phase gate，green-or-blocked）
一個實作階段「green」 iff：
1. `pytest`（unit＋contract）全綠（無 live API）。
2. 該階段所有實作行為可追溯至 confirmed spec 節點（fidelity trace）。
3. 無未解決的規格衝突（有 → 已寫回 store `under_review`，**不繞過**）。
4. run artifacts＋gate evidence 已 commit（diffable）。

任一不滿足 → **blocked**，停下回報，不進入下一階段。