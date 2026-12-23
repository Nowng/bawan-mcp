# Risk Metrics Enhancement: Historical VaR + Beta-weighted Delta

**Date:** 2026-12-23  
**Status:** Approved  
**Scope:** Portfolio risk computation enhancement for LLM automated research

---

## Intent & Why

**Problem:** 现有 risk dashboard 仅提供 parametric VaR（假设正态分布），无法捕捉真实的市场尾部风险；同时缺乏对大盘敏感度（beta delta）的量化，无法支持对冲决策。

**Why now:** 用户需要这些指标作为 LLM 自动研究的工具功能，让 LLM 能够：
1. 评估组合的实际历史风险（非理论分布假设）
2. 量化组合对大盘的敏感度，支持对冲决策
3. 通过可调整参数的工具，组合成自动化研究工作流

**Who:** LLM 自动研究系统（通过 MCP 工具调用）

---

## Goals

1. **Historical VaR**：基于实际历史报酬计算 VaR，支持自定义时间窗口（默认 30 天）和置信水平（默认 95%）
2. **Beta-weighted delta**：计算各持仓的 beta（相对于 SPY）和组合 beta，量化市场敏感度
3. **工具暴露**：两个新 MCP 工具，供 LLM 调用和组合
4. **符合现有架构**：遵循 bawan layers 契約（I/O 在 service，纯计算在 risk.py）

---

## Non-goals

- ❌ 实时计算（非 streaming，按需计算）
- ❌ 快取层（当前无性能瓶颈，暂不优化）
- ❌ 外部 beta 数据源集成（如 yfinance，当前 TWSEAPIClient 不提供）
- ❌ 修改现有 parametric VaR（保留，作为对比基准）

---

## Anti-goals

- ❌ 依赖外部 API 计算 beta（纯计算，无外部依赖）
- ❌ 复杂的快取失效逻辑
- ❌ 多基准支持（当前仅 SPY，未来可扩展）

---

## Constraints

1. **数据源**：仅使用现有 `PortfolioMarketDataSource.get_price_history()` 接口
2. **性能**：多次 API call 可接受（持仓数量通常 < 20）
3. **精度**：float 计算，符合现有 risk.py 风格
4. **架构**：必须通过 layers 契約测试（technical layer 不能依赖 portfolio layer）

---

## Approaches

### 选定方案：方案 A（纯计算）

**Historical VaR：**
- 从各持仓的 price history 计算每日报酬
- 合成组合每日报酬（按权重加权）
- 取历史报酬序列的分位数作为 VaR
- 默认窗口：30 天，置信水平：95%

**Beta delta：**
- 对每个持仓：fetch (symbol, SPY) 的 price history
- 计算 daily returns → covariance 和 variance
- Beta = Cov(stock_return, market_return) / Var(market_return)
- 组合 beta = Σ(weight_i × beta_i)

**优点：**
- 复用现有基础设施（`get_price_history` 已在 regime detection 中使用）
- 无外部依赖，稳定可控
- 符合 layers 契約（I/O 在 service，计算在 risk.py）
- 对 LLM 工具友好（可调整参数）

**缺点：**
- 需要多次 API call（每个持仓 + SPY）
- 计算延迟可能较高（持仓多时）
- **缓解：** 批次并行 fetch（在 service layer），后续可加快取

### 未选方案

- **方案 B（批次 I/O + 快取）**：过度优化，当前无性能瓶颈
- **方案 C（混合外部来源）**：当前无外部 beta 来源，接口过度设计

---

## Design: 实现细节

### 1. 新增纯计算函数（`bawan/portfolio/risk.py`）

#### `compute_historical_var()`
```python
def compute_historical_var(
    position_returns: dict[str, pd.Series],  # symbol -> daily returns
    weights: dict[str, float],                # symbol -> portfolio weight
    confidence: float = 0.95,
) -> float:
    """Compute historical VaR from portfolio returns."""
    # 1. 合成组合 daily returns (weighted sum)
    # 2. 取 (1 - confidence) 分位数
    # 3. 返回正值（损失金额）
```

#### `compute_beta_weights()`
```python
def compute_beta_weights(
    position_returns: dict[str, pd.Series],  # symbol -> daily returns
    market_returns: pd.Series,                # SPY daily returns
) -> dict[str, float]:
    """Compute beta for each position relative to market."""
    # 1. 对每个 symbol: 对齐 returns 序列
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
    # 1. 并行 fetch 各持仓 + SPY 的 price history
    # 2. 计算 daily returns
    # 3. 计算 weights
    # 4. 调用 compute_historical_var()
```

#### `get_beta_exposure()`
```python
async def get_beta_exposure(
    positions: list[PositionExposure],
    market_data: PortfolioMarketDataSource,
) -> dict[str, float]:
    """Fetch price histories, compute betas."""
    # 1. 并行 fetch 各持仓 + SPY 的 price history
    # 2. 计算 daily returns
    # 3. 调用 compute_beta_weights()
    # 4. 计算 portfolio beta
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
            "market_sensitivity": "high"  # 可选分类
        }
    """
```

### 4. 数据流

```
LLM 调用工具
  ↓
tools.py: portfolio_get_historical_var(portfolio_name, window_days=30)
  ↓
service.py: get_risk_dashboard() → positions
  ↓
service_risk.py: get_historical_var(positions, market_data, window_days, confidence)
  ↓
  ├─ 并行 fetch price histories (asyncio.gather)
  ├─ 计算 daily returns
  └─ 调用 risk.py: compute_historical_var(returns, weights, confidence)
  ↓
返回 {"historical_var": 12345.67, ...}
```

---

## 边界情况处理

1. **持仓为空**：返回 0 或错误信息
2. **历史数据不足**：返回错误（"insufficient history for X days"）
3. **API 失败**：记录警告，返回错误（符合现有 `detect_market_regime` 风格）
4. **Beta 计算异常**：返回 None 或 0（数据质量问题）

---

## 测试策略

1. **单元测试（risk.py）**：
   - `compute_historical_var()`：mock returns 序列，验证分位数计算
   - `compute_beta_weights()`：mock returns，验证协方差公式
   - `compute_portfolio_beta()`：验证加权平均

2. **集成测试（service_risk.py）**：
   - Mock `PortfolioMarketDataSource.get_price_history()`
   - 验证 I/O 编排和错误处理

3. **工具测试（tools.py）**：
   - Mock service 调用
   - 验证参数传递和返回值格式

---

## 实现顺序

1. **Task 1**：`risk.py` 纯计算函数 + 单元测试
2. **Task 2**：`service_risk.py` I/O 编排 + 集成测试
3. **Task 3**：`tools.py` MCP 工具 + 工具测试
4. **Task 4**：全量回归测试 + lint-imports 验证

---

## 风险与缓解

| 风险 | 缓解 |
|------|------|
| API call 延迟高 | 并行 fetch（asyncio.gather），后续可加快取 |
| 历史数据不足 | 提前检查，返回明确错误信息 |
| Beta 计算精度 | 使用 pandas 内置方法（`.cov()`, `.var()`），精度可控 |
| Layers 契約违反 | 严格遵守：纯计算在 risk.py，I/O 在 service |

---

## 未来扩展（Non-goals，但预留接口）

- 多基准支持（如 QQQ、IWM）：`compute_beta_weights()` 参数化 market_returns
- 快取层：在 service layer 加入 TTL cache
- 外部 beta 数据源：预留 `get_beta_from_external()` 接口

---

## 决策记录

- **2026-12-23**：用户选择方案 A（纯计算），理由：复用现有基础设施、无外部依赖、符合架构
- **默认参数**：window_days=30（约一个月），confidence=0.95
- **基准**：SPY（复用 regime detection 的基准选择）