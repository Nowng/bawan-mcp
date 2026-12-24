# Risk Metrics Enhancement: Historical VaR + Beta-weighted Delta

**Date:** 2026-12-23  
**Status:** Approved  
**Scope:** Portfolio risk computation enhancement for LLM automated research

---

## Intent & Why

**Problem:** 現有 risk dashboard 僅提供 parametric VaR（假設正態分佈），無法捕捉真實的市場尾部風險；同時缺乏對大盤敏感度（beta delta）的量化，無法支援對沖決策。

**Why now:** 使用者需要這些指標作為 LLM 自動研究的工具功能，讓 LLM 能夠：
1. 評估組合的實際歷史風險（非理論分佈假設）
2. 量化組合對大盤的敏感度，支援對沖決策
3. 透過可調整引數的工具，組合成自動化研究工作流

**Who:** LLM 自動研究系統（透過 MCP 工具呼叫）

---

## Goals

1. **Historical VaR**：基於實際歷史報酬計算 VaR，支援自定義時間視窗（預設 30 天）和置信水平（預設 95%）
2. **Beta-weighted delta**：計算各持倉的 beta（相對於 SPY）和組合 beta，量化市場敏感度
3. **工具暴露**：兩個新 MCP 工具，供 LLM 呼叫和組合
4. **符合現有架構**：遵循 bawan layers 契約（I/O 在 service，純計算在 risk.py）

---

## Non-goals

- ❌ 即時計算（非 streaming，按需計算）
- ❌ 快取層（當前無效能瓶頸，暫不最佳化）
- ❌ 外部 beta 資料來源整合（如 yfinance，當前 TWSEAPIClient 不提供）
- ❌ 修改現有 parametric VaR（保留，作為對比基準）

---

## Anti-goals

- ❌ 依賴外部 API 計算 beta（純計算，無外部依賴）
- ❌ 複雜的快取失效邏輯
- ❌ 多基準支援（當前僅 SPY，未來可擴充套件）

---

## Constraints

1. **資料來源**：僅使用現有 `PortfolioMarketDataSource.get_price_history()` 介面
2. **效能**：多次 API call 可接受（持倉數量通常 < 20）
3. **精度**：float 計算，符合現有 risk.py 風格
4. **架構**：必須透過 layers 契約測試（technical layer 不能依賴 portfolio layer）

---

## Approaches

### 選定方案：方案 A（純計算）

**Historical VaR：**
- 從各持倉的 price history 計算每日報酬
- 合成組合每日報酬（按權重加權）
- 取歷史報酬序列的分位數作為 VaR
- 預設視窗：30 天，置信水平：95%

**Beta delta：**
- 對每個持倉：fetch (symbol, SPY) 的 price history
- 計算 daily returns → covariance 和 variance
- Beta = Cov(stock_return, market_return) / Var(market_return)
- 組合 beta = Σ(weight_i × beta_i)

**優點：**
- 複用現有基礎設施（`get_price_history` 已在 regime detection 中使用）
- 無外部依賴，穩定可控
- 符合 layers 契約（I/O 在 service，計算在 risk.py）
- 對 LLM 工具友好（可調整引數）

**缺點：**
- 需要多次 API call（每個持倉 + SPY）
- 計算延遲可能較高（持倉多時）
- **緩解：** 批次並行 fetch（在 service layer），後續可加快取

### 未選方案

- **方案 B（批次 I/O + 快取）**：過度最佳化，當前無效能瓶頸
- **方案 C（混合外部來源）**：當前無外部 beta 來源，介面過度設計

---

## Design: 實現細節

### 1. 新增純計算函式（`bawan/portfolio/risk.py`）

#### `compute_historical_var()`
```python
def compute_historical_var(
    position_returns: dict[str, pd.Series],  # symbol -> daily returns
    weights: dict[str, float],                # symbol -> portfolio weight
    confidence: float = 0.95,
) -> float:
    """Compute historical VaR from portfolio returns."""
    # 1. 合成組合 daily returns (weighted sum)
    # 2. 取 (1 - confidence) 分位數
    # 3. 返回正值（損失金額）
```

#### `compute_beta_weights()`
```python
def compute_beta_weights(
    position_returns: dict[str, pd.Series],  # symbol -> daily returns
    market_returns: pd.Series,                # SPY daily returns
) -> dict[str, float]:
    """Compute beta for each position relative to market."""
    # 1. 對每個 symbol: 對齊 returns 序列
    # 2. beta_i = Cov(stock_i, market) / Var(market)
    # 3. 返回 {symbol: beta}
```

#### `compute_portfolio_beta()`
```python
def compute_portfolio_beta(
    betas: dict[str, float],
    weights: dict[str, float],
) -> float:
    """Weighted average of position betas."""
    # 返回 Σ(weight_i × beta_i)
```

### 2. Service layer I/O（`bawan/portfolio/service_risk.py`）

#### `get_historical_var()`
```python
async def get_historical_var(
    positions: list[PositionExposure],
    market_data: PortfolioMarketDataSource,
    window_days: int = 30,
    confidence: float = 0.95,
) -> float:
    """Fetch price histories, compute returns, call pure function."""
    # 1. 並行 fetch 各持倉 + SPY 的 price history
    # 2. 計算 daily returns
    # 3. 計算 weights
    # 4. 呼叫 compute_historical_var()
```

#### `get_beta_exposure()`
```python
async def get_beta_exposure(
    positions: list[PositionExposure],
    market_data: PortfolioMarketDataSource,
) -> dict[str, float]:
    """Fetch price histories, compute betas."""
    # 1. 並行 fetch 各持倉 + SPY 的 price history
    # 2. 計算 daily returns
    # 3. 呼叫 compute_beta_weights()
    # 4. 計算 portfolio beta
    # 5. 返回 {symbol: beta, "_portfolio": portfolio_beta}
```

### 3. MCP 工具（`bawan/portfolio/tools.py`）

#### `portfolio_get_historical_var()`
```python
@mcp.tool()
async def portfolio_get_historical_var(
    portfolio_name: str,
    window_days: int = 30,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """Historical VaR based on actual returns (not parametric).
    
    Args:
        portfolio_name: Portfolio identifier
        window_days: Lookback window (default 30 days ≈ 1 month)
        confidence: Confidence level (default 0.95)
    
    Returns:
        {"historical_var": float, "confidence": float, "window_days": int}
    """
```

#### `portfolio_get_beta_exposure()`
```python
@mcp.tool()
async def portfolio_get_beta_exposure(
    portfolio_name: str,
) -> dict[str, Any]:
    """Beta-weighted portfolio exposure relative to SPY.
    
    Args:
        portfolio_name: Portfolio identifier
    
    Returns:
        {
            "position_betas": {"AAPL": 1.2, "MSFT": 0.9, ...},
            "portfolio_beta": 1.05,
            "market_sensitivity": "high"  # 可選分類
        }
    """
```

### 4. 資料流

```
LLM 呼叫工具
  ↓
tools.py: portfolio_get_historical_var(portfolio_name, window_days=30)
  ↓
service.py: get_risk_dashboard() → positions
  ↓
service_risk.py: get_historical_var(positions, market_data, window_days, confidence)
  ↓
  ├─ 並行 fetch price histories (asyncio.gather)
  ├─ 計算 daily returns
  └─ 呼叫 risk.py: compute_historical_var(returns, weights, confidence)
  ↓
返回 {"historical_var": 12345.67, ...}
```

---

## 邊界情況處理

1. **持倉為空**：返回 0 或錯誤資訊
2. **歷史資料不足**：返回錯誤（"insufficient history for X days"）
3. **API 失敗**：記錄警告，返回錯誤（符合現有 `detect_market_regime` 風格）
4. **Beta 計算異常**：返回 None 或 0（資料質量問題）

---

## 測試策略

1. **單元測試（risk.py）**：
   - `compute_historical_var()`：mock returns 序列，驗證分位數計算
   - `compute_beta_weights()`：mock returns，驗證協方差公式
   - `compute_portfolio_beta()`：驗證加權平均

2. **整合測試（service_risk.py）**：
   - Mock `PortfolioMarketDataSource.get_price_history()`
   - 驗證 I/O 編排和錯誤處理

3. **工具測試（tools.py）**：
   - Mock service 呼叫
   - 驗證引數傳遞和返回值格式

---

## 實現順序

1. **Task 1**：`risk.py` 純計算函式 + 單元測試
2. **Task 2**：`service_risk.py` I/O 編排 + 整合測試
3. **Task 3**：`tools.py` MCP 工具 + 工具測試
4. **Task 4**：全量回歸測試 + lint-imports 驗證

---

## 風險與緩解

| 風險 | 緩解 |
|------|------|
| API call 延遲高 | 並行 fetch（asyncio.gather），後續可加快取 |
| 歷史資料不足 | 提前檢查，返回明確錯誤資訊 |
| Beta 計算精度 | 使用 pandas 內建方法（`.cov()`, `.var()`），精度可控 |
| Layers 契約違反 | 嚴格遵守：純計算在 risk.py，I/O 在 service |

---

## 未來擴充套件（Non-goals，但預留介面）

- 多基準支援（如 QQQ、IWM）：`compute_beta_weights()` 引數化 market_returns
- 快取層：在 service layer 加入 TTL cache
- 外部 beta 資料來源：預留 `get_beta_from_external()` 介面

---

## 決策記錄

- **2026-12-23**：使用者選擇方案 A（純計算），理由：複用現有基礎設施、無外部依賴、符合架構
- **預設引數**：window_days=30（約一個月），confidence=0.95
- **基準**：SPY（複用 regime detection 的基準選擇）