# Risk Metrics Enhancement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add Historical VaR and Beta-weighted delta computation to portfolio risk dashboard for LLM automated research.

**Architecture:** Pure computation functions in `risk.py` (no I/O), service layer orchestrates data fetching via `get_price_history()`, MCP tools expose to LLM with customizable parameters.

**Tech Stack:** Python 3.11+, pandas (returns calculation), FastMCP (tool registration), pytest (testing)

**Spec:** `docs/superpowers/specs/2026-12-23-risk-metrics-enhancement-design.md`

## Global Constraints

- **資料來源：** 僅使用現有 `PortfolioMarketDataSource.get_price_history()` 介面
- **效能：** 批次並行 fetch（asyncio.gather），無快取層
- **精度：** float 計算，符合現有 risk.py 風格
- **架構：** 必須透過 layers 契約測試（technical layer 不能依賴 portfolio layer）
- **預設引數：** window_days=30, confidence=0.95, 基準=SPY

## Review Focus

1. **空持倉處理：** 組合為空時應返回 0 或明確錯誤，而非崩潰
2. **歷史資料不足：** 請求視窗超過可用歷史時應返回明確錯誤資訊
3. **API 失敗處理：** price history fetch 失敗時應記錄警告並返回錯誤（符合現有風格）
4. **Beta 計算邊界：** 方差為 0 或資料不足時應返回 None 而非除零錯誤
5. **權重歸一化：** 組合權重應正確歸一化（總和=1），避免浮點誤差累積

---

### Task 1: Pure Computation Functions in risk.py

**Files:**
- Modify: `bawan/portfolio/risk.py` (add 3 pure functions)
- Create: `tests/portfolio/test_risk_metrics.py` (unit tests)

**Interfaces:**
- Consumes: `pandas.Series` (daily returns), `dict[str, float]` (weights)
- Produces: 
  - `compute_historical_var(position_returns: dict[str, pd.Series], weights: dict[str, float], confidence: float = 0.95) -> float`
  - `compute_beta_weights(position_returns: dict[str, pd.Series], market_returns: pd.Series) -> dict[str, float]`
  - `compute_portfolio_beta(betas: dict[str, float], weights: dict[str, float]) -> float`

- [ ] **Step 1: Write failing test for `compute_historical_var()`**

```python
# tests/portfolio/test_risk_metrics.py
import pandas as pd
import numpy as np
from bawan.portfolio.risk import compute_historical_var

def test_compute_historical_var_basic():
    """Test VaR calculation with known returns."""
    # Create 3 positions with 100 days of returns
    np.random.seed(42)
    position_returns = {
        "AAPL": pd.Series(np.random.normal(0.001, 0.02, 100)),
        "MSFT": pd.Series(np.random.normal(0.0005, 0.015, 100)),
    }
    weights = {"AAPL": 0.6, "MSFT": 0.4}
    
    result = compute_historical_var(position_returns, weights, confidence=0.95)
    
    # VaR should be positive (loss), and reasonable magnitude
    assert result > 0
    assert isinstance(result, float)
    # With these params, expect VaR around 2-5% of portfolio value
    assert result < 0.1  # less than 10% loss
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/portfolio/test_risk_metrics.py::test_compute_historical_var_basic -v`
Expected: FAIL with "cannot import name 'compute_historical_var'"

- [ ] **Step 3: Implement `compute_historical_var()` in `bawan/portfolio/risk.py`**

```python
def compute_historical_var(
    position_returns: dict[str, pd.Series],
    weights: dict[str, float],
    confidence: float = 0.95,
) -> float:
    """Compute historical VaR from portfolio returns.
    
    Args:
        position_returns: symbol -> daily returns Series
        weights: symbol -> portfolio weight (normalized to sum=1)
        confidence: confidence level (0.95 = 95%)
    
    Returns:
        VaR as positive float (loss amount)
    """
    if not position_returns or not weights:
        return 0.0
    
    # Align all return series to common index
    aligned = pd.DataFrame(position_returns)
    
    # Compute weighted portfolio returns
    portfolio_returns = sum(
        aligned[symbol] * weight for symbol, weight in weights.items()
    )
    
    # Historical VaR: (1 - confidence) percentile of returns
    var_pct = portfolio_returns.quantile(1 - confidence)
    
    # Return as positive loss (negate the percentile)
    return abs(var_pct)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/portfolio/test_risk_metrics.py::test_compute_historical_var_basic -v`
Expected: PASS

- [ ] **Step 5: Write failing test for `compute_beta_weights()`**

```python
def test_compute_beta_weights_basic():
    """Test beta calculation with known covariance."""
    np.random.seed(42)
    # Create market returns (SPY)
    market_returns = pd.Series(np.random.normal(0.0005, 0.01, 100))
    
    # Create position returns with known beta relationships
    position_returns = {
        "AAPL": market_returns * 1.5 + pd.Series(np.random.normal(0, 0.005, 100)),
        "MSFT": market_returns * 0.8 + pd.Series(np.random.normal(0, 0.005, 100)),
    }
    
    result = compute_beta_weights(position_returns, market_returns)
    
    assert "AAPL" in result
    assert "MSFT" in result
    # AAPL should have beta ~1.5, MSFT ~0.8
    assert 1.0 < result["AAPL"] < 2.0
    assert 0.5 < result["MSFT"] < 1.2
```

- [ ] **Step 6: Run test to verify it fails**

Run: `pytest tests/portfolio/test_risk_metrics.py::test_compute_beta_weights_basic -v`
Expected: FAIL with "cannot import name 'compute_beta_weights'"

- [ ] **Step 7: Implement `compute_beta_weights()` in `bawan/portfolio/risk.py`**

```python
def compute_beta_weights(
    position_returns: dict[str, pd.Series],
    market_returns: pd.Series,
) -> dict[str, float]:
    """Compute beta for each position relative to market.
    
    Beta = Cov(stock, market) / Var(market)
    
    Args:
        position_returns: symbol -> daily returns Series
        market_returns: market (SPY) daily returns Series
    
    Returns:
        {symbol: beta}, beta=None if insufficient data
    """
    if not position_returns:
        return {}
    
    market_var = market_returns.var()
    if market_var == 0:
        return {symbol: None for symbol in position_returns}
    
    betas = {}
    for symbol, returns in position_returns.items():
        # Align series (inner join on common dates)
        aligned = pd.concat([returns, market_returns], axis=1).dropna()
        
        if len(aligned) < 10:  # minimum data requirement
            betas[symbol] = None
            continue
        
        cov = aligned.cov().iloc[0, 1]
        beta = cov / aligned.iloc[:, 1].var()
        betas[symbol] = beta
    
    return betas
```

- [ ] **Step 8: Run test to verify it passes**

Run: `pytest tests/portfolio/test_risk_metrics.py::test_compute_beta_weights_basic -v`
Expected: PASS

- [ ] **Step 9: Write failing test for `compute_portfolio_beta()`**

```python
def test_compute_portfolio_beta_weighted_average():
    """Test portfolio beta is weighted average of position betas."""
    betas = {"AAPL": 1.5, "MSFT": 0.8}
    weights = {"AAPL": 0.6, "MSFT": 0.4}
    
    result = compute_portfolio_beta(betas, weights)
    
    # Expected: 0.6 * 1.5 + 0.4 * 0.8 = 0.9 + 0.32 = 1.22
    assert abs(result - 1.22) < 0.01
```

- [ ] **Step 10: Run test to verify it fails**

Run: `pytest tests/portfolio/test_risk_metrics.py::test_compute_portfolio_beta_weighted_average -v`
Expected: FAIL with "cannot import name 'compute_portfolio_beta'"

- [ ] **Step 11: Implement `compute_portfolio_beta()` in `bawan/portfolio/risk.py`**

```python
def compute_portfolio_beta(
    betas: dict[str, float],
    weights: dict[str, float],
) -> float:
    """Compute weighted average of position betas.
    
    Args:
        betas: {symbol: beta}, may contain None values
        weights: {symbol: weight}
    
    Returns:
        Portfolio beta (weighted average, excluding None betas)
    """
    if not betas or not weights:
        return 0.0
    
    total_weight = 0.0
    weighted_beta_sum = 0.0
    
    for symbol, beta in betas.items():
        if beta is None or symbol not in weights:
            continue
        weight = weights[symbol]
        weighted_beta_sum += weight * beta
        total_weight += weight
    
    if total_weight == 0:
        return 0.0
    
    return weighted_beta_sum / total_weight
```

- [ ] **Step 12: Run test to verify it passes**

Run: `pytest tests/portfolio/test_risk_metrics.py::test_compute_portfolio_beta_weighted_average -v`
Expected: PASS

- [ ] **Step 13: Add edge case tests**

```python
def test_compute_historical_var_empty_portfolio():
    """Empty portfolio should return 0."""
    result = compute_historical_var({}, {}, confidence=0.95)
    assert result == 0.0

def test_compute_beta_weights_insufficient_data():
    """Insufficient data should return None for that symbol."""
    market_returns = pd.Series([0.01] * 5)  # too short
    position_returns = {"AAPL": pd.Series([0.02] * 5)}
    
    result = compute_beta_weights(position_returns, market_returns)
    assert result["AAPL"] is None

def test_compute_portfolio_beta_with_none_betas():
    """None betas should be excluded from average."""
    betas = {"AAPL": 1.5, "MSFT": None, "GOOGL": 1.0}
    weights = {"AAPL": 0.5, "MSFT": 0.3, "GOOGL": 0.2}
    
    result = compute_portfolio_beta(betas, weights)
    # Should only average AAPL (1.5) and GOOGL (1.0)
    # Weighted: (0.5*1.5 + 0.2*1.0) / (0.5+0.2) = 0.95 / 0.7 ≈ 1.357
    assert abs(result - 1.357) < 0.01
```

- [ ] **Step 14: Run all tests in test_risk_metrics.py**

Run: `pytest tests/portfolio/test_risk_metrics.py -v`
Expected: All tests PASS

- [ ] **Step 15: Run ruff check and format**

Run: `.venv/bin/ruff check bawan/portfolio/risk.py tests/portfolio/test_risk_metrics.py`
Expected: All checks passed

Run: `.venv/bin/ruff format bawan/portfolio/risk.py tests/portfolio/test_risk_metrics.py`
Expected: Files formatted

- [ ] **Step 16: Commit**

```bash
git add bawan/portfolio/risk.py tests/portfolio/test_risk_metrics.py
git commit -m "feat(portfolio): add historical VaR and beta computation functions"
```

---

### Task 2: Service Layer I/O Orchestration

**Files:**
- Modify: `bawan/portfolio/service_risk.py` (add 2 async functions)
- Modify: `tests/portfolio/test_service.py` (add integration tests)

**Interfaces:**
- Consumes: Task 1's `compute_historical_var()`, `compute_beta_weights()`, `compute_portfolio_beta()`
- Produces:
  - `async get_historical_var(positions: list[PositionExposure], market_data: PortfolioMarketDataSource, window_days: int = 30, confidence: float = 0.95) -> float`
  - `async get_beta_exposure(positions: list[PositionExposure], market_data: PortfolioMarketDataSource) -> dict[str, Any]`

- [ ] **Step 1: Write failing test for `get_historical_var()`**

```python
# tests/portfolio/test_service.py (append to existing file)
from bawan.portfolio.service_risk import get_historical_var
from unittest.mock import AsyncMock, MagicMock

@pytest.mark.asyncio
async def test_get_historical_var_with_mock_data():
    """Test historical VaR calculation with mocked price history."""
    # Create mock positions
    positions = [
        PositionExposure(
            symbol="AAPL", shares=100, cost_basis=150.0, current_price=155.0, sector="Technology"
        ),
        PositionExposure(
            symbol="MSFT", shares=50, cost_basis=300.0, current_price=310.0, sector="Technology"
        ),
    ]
    
    # Mock market_data.get_price_history
    mock_market_data = MagicMock()
    np.random.seed(42)
    mock_market_data.get_price_history = AsyncMock(
        side_effect=lambda symbol, start, end: pd.DataFrame({
            "Close": np.random.normal(150, 5, 30)  # 30 days of prices
        })
    )
    
    result = await get_historical_var(
        positions, mock_market_data, window_days=30, confidence=0.95
    )
    
    assert isinstance(result, float)
    assert result > 0  # VaR should be positive
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/portfolio/test_service.py::test_get_historical_var_with_mock_data -v`
Expected: FAIL with "cannot import name 'get_historical_var'"

- [ ] **Step 3: Implement `get_historical_var()` in `bawan/portfolio/service_risk.py`**

```python
async def get_historical_var(
    positions: list[PositionExposure],
    market_data: PortfolioMarketDataSource,
    window_days: int = 30,
    confidence: float = 0.95,
) -> float:
    """Compute historical VaR from price histories.
    
    Fetches price histories for all positions, computes daily returns,
    and calls pure computation function.
    """
    if not positions:
        return 0.0
    
    # Calculate start date for lookback window
    end_date = date.today()
    start_date = end_date - timedelta(days=window_days + 10)  # buffer for weekends
    
    # Fetch price histories in parallel
    async def fetch_history(symbol: str) -> pd.DataFrame:
        try:
            return await market_data.get_price_history(symbol, start_date, end_date)
        except Exception as e:
            logger.warning(f"Failed to fetch history for {symbol}: {e}")
            raise
    
    histories = await asyncio.gather(
        *[fetch_history(pos.symbol) for pos in positions],
        return_exceptions=True
    )
    
    # Check for failures
    for symbol, result in zip([p.symbol for p in positions], histories):
        if isinstance(result, Exception):
            raise ValueError(f"Failed to fetch history for {symbol}: {result}")
    
    # Compute daily returns for each position
    position_returns = {}
    for pos, history in zip(positions, histories):
        if len(history) < 2:
            raise ValueError(f"Insufficient history for {pos.symbol}")
        returns = history["Close"].pct_change().dropna()
        position_returns[pos.symbol] = returns
    
    # Calculate weights (by current value)
    total_value = sum(pos.shares * pos.current_price for pos in positions)
    weights = {
        pos.symbol: (pos.shares * pos.current_price) / total_value
        for pos in positions
    }
    
    # Call pure computation function
    from bawan.portfolio.risk import compute_historical_var
    return compute_historical_var(position_returns, weights, confidence)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/portfolio/test_service.py::test_get_historical_var_with_mock_data -v`
Expected: PASS

- [ ] **Step 5: Write failing test for `get_beta_exposure()`**

```python
@pytest.mark.asyncio
async def test_get_beta_exposure_with_mock_data():
    """Test beta exposure calculation with mocked price history."""
    positions = [
        PositionExposure(
            symbol="AAPL", shares=100, cost_basis=150.0, current_price=155.0, sector="Technology"
        ),
    ]
    
    mock_market_data = MagicMock()
    np.random.seed(42)
    
    # Mock SPY and AAPL history
    async def mock_get_history(symbol, start, end):
        if symbol == "SPY":
            return pd.DataFrame({"Close": np.random.normal(400, 5, 30)})
        else:
            return pd.DataFrame({"Close": np.random.normal(150, 5, 30)})
    
    mock_market_data.get_price_history = mock_get_history
    
    result = await get_beta_exposure(positions, mock_market_data)
    
    assert "position_betas" in result
    assert "portfolio_beta" in result
    assert "AAPL" in result["position_betas"]
```

- [ ] **Step 6: Run test to verify it fails**

Run: `pytest tests/portfolio/test_service.py::test_get_beta_exposure_with_mock_data -v`
Expected: FAIL with "cannot import name 'get_beta_exposure'"

- [ ] **Step 7: Implement `get_beta_exposure()` in `bawan/portfolio/service_risk.py`**

```python
async def get_beta_exposure(
    positions: list[PositionExposure],
    market_data: PortfolioMarketDataSource,
) -> dict[str, Any]:
    """Compute beta exposure for portfolio relative to SPY.
    
    Returns:
        {
            "position_betas": {symbol: beta},
            "portfolio_beta": float,
            "market_sensitivity": str  # "low" (<0.5), "medium" (0.5-1.5), "high" (>1.5)
        }
    """
    if not positions:
        return {"position_betas": {}, "portfolio_beta": 0.0, "market_sensitivity": "low"}
    
    # Fetch SPY history (benchmark)
    end_date = date.today()
    start_date = end_date - timedelta(days=40)  # ~30 trading days
    
    try:
        spy_history = await market_data.get_price_history("SPY", start_date, end_date)
        spy_returns = spy_history["Close"].pct_change().dropna()
    except Exception as e:
        logger.warning(f"Failed to fetch SPY history: {e}")
        raise ValueError(f"Failed to fetch SPY history: {e}")
    
    # Fetch position histories in parallel
    async def fetch_history(symbol: str) -> pd.DataFrame:
        try:
            return await market_data.get_price_history(symbol, start_date, end_date)
        except Exception as e:
            logger.warning(f"Failed to fetch history for {symbol}: {e}")
            raise
    
    histories = await asyncio.gather(
        *[fetch_history(pos.symbol) for pos in positions],
        return_exceptions=True
    )
    
    # Check for failures
    for symbol, result in zip([p.symbol for p in positions], histories):
        if isinstance(result, Exception):
            raise ValueError(f"Failed to fetch history for {symbol}: {result}")
    
    # Compute daily returns for each position
    position_returns = {}
    for pos, history in zip(positions, histories):
        if len(history) < 2:
            logger.warning(f"Insufficient history for {pos.symbol}, beta will be None")
            position_returns[pos.symbol] = pd.Series([])
        else:
            returns = history["Close"].pct_change().dropna()
            position_returns[pos.symbol] = returns
    
    # Calculate weights
    total_value = sum(pos.shares * pos.current_price for pos in positions)
    weights = {
        pos.symbol: (pos.shares * pos.current_price) / total_value
        for pos in positions
    }
    
    # Call pure computation functions
    from bawan.portfolio.risk import compute_beta_weights, compute_portfolio_beta
    
    betas = compute_beta_weights(position_returns, spy_returns)
    portfolio_beta = compute_portfolio_beta(betas, weights)
    
    # Classify market sensitivity
    if portfolio_beta < 0.5:
        sensitivity = "low"
    elif portfolio_beta < 1.5:
        sensitivity = "medium"
    else:
        sensitivity = "high"
    
    return {
        "position_betas": betas,
        "portfolio_beta": portfolio_beta,
        "market_sensitivity": sensitivity,
    }
```

- [ ] **Step 8: Run test to verify it passes**

Run: `pytest tests/portfolio/test_service.py::test_get_beta_exposure_with_mock_data -v`
Expected: PASS

- [ ] **Step 9: Add edge case tests**

```python
@pytest.mark.asyncio
async def test_get_historical_var_empty_portfolio():
    """Empty portfolio should return 0."""
    positions = []
    mock_market_data = MagicMock()
    
    result = await get_historical_var(positions, mock_market_data)
    assert result == 0.0

@pytest.mark.asyncio
async def test_get_beta_exposure_empty_portfolio():
    """Empty portfolio should return zero beta."""
    positions = []
    mock_market_data = MagicMock()
    
    result = await get_beta_exposure(positions, mock_market_data)
    assert result["portfolio_beta"] == 0.0
    assert result["market_sensitivity"] == "low"
```

- [ ] **Step 10: Run all new tests**

Run: `pytest tests/portfolio/test_service.py::test_get_historical_var_empty_portfolio tests/portfolio/test_service.py::test_get_beta_exposure_empty_portfolio tests/portfolio/test_service.py::test_get_historical_var_with_mock_data tests/portfolio/test_service.py::test_get_beta_exposure_with_mock_data -v`
Expected: All tests PASS

- [ ] **Step 11: Run ruff check and format**

Run: `.venv/bin/ruff check bawan/portfolio/service_risk.py tests/portfolio/test_service.py`
Expected: All checks passed

Run: `.venv/bin/ruff format bawan/portfolio/service_risk.py tests/portfolio/test_service.py`
Expected: Files formatted

- [ ] **Step 12: Commit**

```bash
git add bawan/portfolio/service_risk.py tests/portfolio/test_service.py
git commit -m "feat(portfolio): add service layer I/O for historical VaR and beta exposure"
```

---

### Task 3: MCP Tools Exposure

**Files:**
- Modify: `bawan/portfolio/tools.py` (add 2 MCP tools)
- Modify: `tests/portfolio/test_tools.py` (add tool tests)

**Interfaces:**
- Consumes: Task 2's `get_historical_var()`, `get_beta_exposure()`
- Produces:
  - `async portfolio_get_historical_var(portfolio_name: str, window_days: int = 30, confidence: float = 0.95) -> dict[str, Any]`
  - `async portfolio_get_beta_exposure(portfolio_name: str) -> dict[str, Any]`

- [ ] **Step 1: Write failing test for `portfolio_get_historical_var()`**

```python
# tests/portfolio/test_tools.py (append to existing file)
from bawan.portfolio.tools import portfolio_get_historical_var

@pytest.mark.asyncio
async def test_portfolio_get_historical_var_tool():
    """Test historical VaR MCP tool."""
    # Setup: create service with mock data
    service = MagicMock()
    service.get_positions.return_value = [
        PositionExposure(
            symbol="AAPL", shares=100, cost_basis=150.0, current_price=155.0, sector="Technology"
        ),
    ]
    
    from bawan.portfolio.service_risk import get_historical_var
    # Mock the service_risk function
    with patch("bawan.portfolio.service_risk.get_historical_var", return_value=0.05):
        result = await portfolio_get_historical_var(
            portfolio_name="test_portfolio",
            window_days=30,
            confidence=0.95
        )
    
    assert "historical_var" in result
    assert "confidence" in result
    assert "window_days" in result
    assert result["historical_var"] == 0.05
    assert result["confidence"] == 0.95
    assert result["window_days"] == 30
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/portfolio/test_tools.py::test_portfolio_get_historical_var_tool -v`
Expected: FAIL with "cannot import name 'portfolio_get_historical_var'"

- [ ] **Step 3: Implement `portfolio_get_historical_var()` in `bawan/portfolio/tools.py`**

```python
@mcp.tool()
async def portfolio_get_historical_var(
    portfolio_name: str,
    window_days: int = 30,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """Historical VaR based on actual returns (not parametric).
    
    Computes Value at Risk using historical portfolio returns over the
    specified window, rather than assuming a normal distribution.
    
    Args:
        portfolio_name: Portfolio identifier
        window_days: Lookback window in days (default 30 ≈ 1 month)
        confidence: Confidence level (default 0.95 = 95%)
    
    Returns:
        {
            "historical_var": float,  # VaR as positive loss amount
            "confidence": float,
            "window_days": int
        }
    """
    from bawan.portfolio.service_risk import get_historical_var
    
    service = _require_service()
    positions = await service.get_positions(portfolio_name)
    
    var_value = await get_historical_var(
        positions, service.market_data, window_days, confidence
    )
    
    return {
        "historical_var": var_value,
        "confidence": confidence,
        "window_days": window_days,
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/portfolio/test_tools.py::test_portfolio_get_historical_var_tool -v`
Expected: PASS

- [ ] **Step 5: Write failing test for `portfolio_get_beta_exposure()`**

```python
from bawan.portfolio.tools import portfolio_get_beta_exposure

@pytest.mark.asyncio
async def test_portfolio_get_beta_exposure_tool():
    """Test beta exposure MCP tool."""
    service = MagicMock()
    service.get_positions.return_value = [
        PositionExposure(
            symbol="AAPL", shares=100, cost_basis=150.0, current_price=155.0, sector="Technology"
        ),
    ]
    
    from bawan.portfolio.service_risk import get_beta_exposure
    mock_result = {
        "position_betas": {"AAPL": 1.2},
        "portfolio_beta": 1.2,
        "market_sensitivity": "medium"
    }
    
    with patch("bawan.portfolio.service_risk.get_beta_exposure", return_value=mock_result):
        result = await portfolio_get_beta_exposure(portfolio_name="test_portfolio")
    
    assert "position_betas" in result
    assert "portfolio_beta" in result
    assert "market_sensitivity" in result
    assert result["portfolio_beta"] == 1.2
```

- [ ] **Step 6: Run test to verify it fails**

Run: `pytest tests/portfolio/test_tools.py::test_portfolio_get_beta_exposure_tool -v`
Expected: FAIL with "cannot import name 'portfolio_get_beta_exposure'"

- [ ] **Step 7: Implement `portfolio_get_beta_exposure()` in `bawan/portfolio/tools.py`**

```python
@mcp.tool()
async def portfolio_get_beta_exposure(
    portfolio_name: str,
) -> dict[str, Any]:
    """Beta-weighted portfolio exposure relative to SPY.
    
    Computes beta for each position and the portfolio as a whole,
    measuring sensitivity to market movements. Useful for hedging
    decisions and market risk assessment.
    
    Args:
        portfolio_name: Portfolio identifier
    
    Returns:
        {
            "position_betas": {symbol: beta},  # beta per position
            "portfolio_beta": float,            # weighted average beta
            "market_sensitivity": str           # "low" (<0.5), "medium" (0.5-1.5), "high" (>1.5)
        }
    """
    from bawan.portfolio.service_risk import get_beta_exposure
    
    service = _require_service()
    positions = await service.get_positions(portfolio_name)
    
    result = await get_beta_exposure(positions, service.market_data)
    
    return result
```

- [ ] **Step 8: Run test to verify it passes**

Run: `pytest tests/portfolio/test_tools.py::test_portfolio_get_beta_exposure_tool -v`
Expected: PASS

- [ ] **Step 9: Add edge case tests**

```python
@pytest.mark.asyncio
async def test_portfolio_get_historical_var_empty_portfolio():
    """Empty portfolio should return 0 VaR."""
    service = MagicMock()
    service.get_positions.return_value = []
    
    with patch("bawan.portfolio.service_risk.get_historical_var", return_value=0.0):
        result = await portfolio_get_historical_var(portfolio_name="empty_portfolio")
    
    assert result["historical_var"] == 0.0

@pytest.mark.asyncio
async def test_portfolio_get_beta_exposure_custom_window():
    """Test custom window_days parameter."""
    service = MagicMock()
    service.get_positions.return_value = []
    
    with patch("bawan.portfolio.service_risk.get_historical_var", return_value=0.03):
        result = await portfolio_get_historical_var(
            portfolio_name="test",
            window_days=60,
            confidence=0.99
        )
    
    assert result["window_days"] == 60
    assert result["confidence"] == 0.99
```

- [ ] **Step 10: Run all new tests**

Run: `pytest tests/portfolio/test_tools.py::test_portfolio_get_historical_var_tool tests/portfolio/test_tools.py::test_portfolio_get_beta_exposure_tool tests/portfolio/test_tools.py::test_portfolio_get_historical_var_empty_portfolio tests/portfolio/test_tools.py::test_portfolio_get_beta_exposure_custom_window -v`
Expected: All tests PASS

- [ ] **Step 11: Run ruff check and format**

Run: `.venv/bin/ruff check bawan/portfolio/tools.py tests/portfolio/test_tools.py`
Expected: All checks passed

Run: `.venv/bin/ruff format bawan/portfolio/tools.py tests/portfolio/test_tools.py`
Expected: Files formatted

- [ ] **Step 12: Commit**

```bash
git add bawan/portfolio/tools.py tests/portfolio/test_tools.py
git commit -m "feat(portfolio): add MCP tools for historical VaR and beta exposure"
```

---

### Task 4: Full Regression Testing

**Files:**
- No new files
- Verify: all existing tests still pass

**Interfaces:**
- Consumes: Tasks 1-3's implementations
- Produces: Validation that changes don't break existing functionality

- [ ] **Step 1: Run full portfolio test suite**

Run: `pytest tests/portfolio/ -v --tb=short`
Expected: All tests PASS (existing + new)

- [ ] **Step 2: Run contract tests**

Run: `pytest tests/contract/ -v --tb=short`
Expected: All tests PASS

- [ ] **Step 3: Run lint-imports check**

Run: `.venv/bin/lint-imports`
Expected: 13/13 contracts kept, 0 broken

- [ ] **Step 4: Run ruff check on entire codebase**

Run: `.venv/bin/ruff check bawan/ tests/`
Expected: All checks passed

- [ ] **Step 5: Run full non-integration test suite**

Run: `pytest tests/ -v --tb=short -m "not integration"`
Expected: All tests PASS

- [ ] **Step 6: Run integration tests (if available)**

Run: `pytest tests/ -v --tb=short -m integration`
Expected: All tests PASS (or skipped if no integration tests)

- [ ] **Step 7: Check git status**

Run: `git status`
Expected: Clean working tree (all changes committed)

- [ ] **Step 8: Final commit (if any fixes needed)**

If any fixes were needed in steps 1-7:
```bash
git add .
git commit -m "fix: address regression issues in risk metrics enhancement"
```

---

## Execution Notes

**Dependencies between tasks:**
- Task 2 depends on Task 1 (uses pure functions)
- Task 3 depends on Task 2 (uses service functions)
- Task 4 validates all previous tasks

**Estimated time:**
- Task 1: 30-45 minutes (pure functions + tests)
- Task 2: 45-60 minutes (I/O orchestration + tests)
- Task 3: 30-45 minutes (MCP tools + tests)
- Task 4: 15-30 minutes (regression testing)

**Total:** 2-3.5 hours

**Risk mitigation:**
- Each task ends with a commit (incremental progress)
- Task 4 catches any integration issues
- Existing test suite validates no regressions