# bawan 研究迴圈 Playbook（RD-Agent 式）

搭配 `run_research_loop` prompt 與 `research_loop_*` 實驗ledger工具使用的標準迴圈走法。
目標：把「假說 → 回測/因子評估 → 結論」的研究過程結構化登記，避免重複實驗、讓結論可追溯。

## 迴圈走法（五步）

1. **登記假說**：`research_loop_create_experiment(hypothesis, strategy, symbol, start_date, end_date, parameters)`
   - 回傳 `{"status": "success", "duplicate": false, "experiment": {...}}`；若簽名重複回 `{"duplicate": true, "existing_id": N}` 且**不插入**任何資料——此時改用 `existing_id` 繼續。
2. **取得證據**：用 `backtesting_run_backtest` 看整體績效，或用 `backtesting_export_signals` 取訊號表做因子評估（對比表見下）。
3. **記錄發現**：`research_loop_record_finding(experiment_id, kind, content, metrics)`
   - `kind` ∈ `hypothesis_test`｜`metric_observation`｜`factor_evaluation`｜`other`
   - `metrics` 放結構化數字（例如 `{"ic": 0.03, "horizon": 5}`）；`content` 只引用工具輸出的數字，不寫推測。
4. **推進狀態**：`research_loop_update_experiment(experiment_id, status, notes)`
   - 狀態生命週期：`proposed` → `running` → `completed`｜`abandoned`；`notes` 給定時整體取代舊值。
5. **檢視全域性**：`research_loop_list_experiments(status, symbol, limit)` 最新優先；迴圈收尾時把結論寫成 `hypothesis_test` finding 並標記 `completed` 或 `abandoned`。

## factor 橋配方（export_signals → factor 工具）

`backtesting_export_signals` 與 `factor_*` 工具共用同一 records 格式，可直接橋接：

```json
[{"ticker": "2330", "date": "2026-06-01", "value": 1.0}, ...]
```

- `value`：策略訊號（1.0＝進場持有、0.0＝不持有）；warmup 窗內為 `0.0`（float，**非 NaN**）。
- `date`：`YYYY-MM-DD`（帶連字號，與 backtest 日期引數 `YYYYMMDD` 不同——轉換後再傳）。
- 銜接方式：
  - `factor_ic(records, horizon=5)`：逐日截面 Spearman IC、ICIR/t-stat。
  - `factor_quantile_returns(records)`：分數量化前視報酬（quantile spread）。
  - `factor_turnover(records, periods=1)`：rank 自相關換手率。
- 多檔研究：把各 symbol 的 records 合併成同一 list（ticker 鍵區分）再餵截面工具。

## dedup 規則

- 簽名＝`sha256(hypothesis|strategy|symbol|start|end|sorted params JSON)`。
- **同引數不重複登記**：create 回 `duplicate: true` 時直接使用回傳的 `existing_id`，把新證據掛到同一 experiment 下。
- 引數順序不影響簽名（params 以 sorted JSON 計算）；但 hypothesis 文字、strategy、symbol、起訖日、任一 parameter 值不同＝不同簽名。

## 停止條件（滿足其一即收尾）

1. 假說被證據證偽（IC 方向反轉、績效顯著劣於基準）→ 記 `hypothesis_test` finding → `abandoned`。
2. 連續 3 次因子評估 IC 不顯著（|t| < 2）且無新線索 → `abandoned` 或降級為 `metric_observation` 記錄後 `completed`。
3. 假說驗證完成（指標達標或機制確認）→ `completed`。
4. 使用者中斷／改方向 → 以目前進度標記狀態後停止，不得默默丟棄。

## 容易混淆：`backtesting_export_signals` vs `backtesting_run_backtest`

| | `backtesting_run_backtest` | `backtesting_export_signals` |
|---|---|---|
| 目的 | 看**績效**（報酬、Sharpe、回撤、交易明細） | 取**訊號時間序列**（餵給 factor 工具或外部分析） |
| 輸出 | metrics dict＋trades＋分析報告 | records list（ticker/date/value） |
| 適用時機 | 「這個策略賺不賺錢？」 | 「這個訊號當因子有效嗎？」（IC/quantile/turnover 評估） |
| 共同點 | 同一天氣、同引數語義（14 種策略模板通用）；皆唯讀、無伺服器端狀態 | 同左 |

## 注意事項

- `research_loop_*` 四支工具**always registered**（無 extra gate；registry 空 tag 集合＝不讀任何外部資料源，scheduler 先例）——但它是全套唯一會寫資料的網域。
- ledger 工具帶 **write annotations**（portfolio `_ADD_ANNOTATIONS` 先例），寫入本地 SQLite `bawan.db`（runtime 產物、不進版控）——與 backtest 系列純計算、無伺服器端狀態的工具不同。
- prompt `run_research_loop` 需 `[backtesting]` 選裝；未安裝時不註冊（總 prompt 數 13→11）。