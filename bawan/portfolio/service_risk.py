"""Risk-dashboard orchestration, split out of `service.py` to stay under the
package's 500-line file-size cap (`tests/structure/test_harness_rules.py`).

Same layer as `service.py` in the layers contract (`service : service_risk`
-- non-independent, each may import the other) and follows the same shape:
this module owns the risk-specific I/O sequencing (market index history for
regime detection and beta calculation) while `PortfolioService` does its own
position/price reads and passes the results in here, so `risk.py` stays pure
either way.

Ports `maverick/portfolio/service_risk.py` verbatim (spec node `bawan.portfolio.service-risk`).
Import adaptations per `bawan/p3b-porting-contract.md` §1; all other lines identical.
"""

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Any, Literal

import pandas as pd

from bawan.platform.telemetry import get_logger
from bawan.portfolio import risk
from bawan.portfolio.config import PortfolioSettings
from bawan.portfolio.types import (
    PositionExposure,
    PositionPayload,
    PositionRiskCheck,
    RegimeAdjustedSizing,
    RiskAlertsResult,
    RiskDashboard,
)

if TYPE_CHECKING:
    from bawan.portfolio.market_adapter import PortfolioMarketDataSource

logger = get_logger(__name__)


async def resolve_sector(market_data: "PortfolioMarketDataSource", ticker: str) -> str | None:
    """Best-effort GICS sector for `ticker` via fundamentals; any provider
    failure returns None (the position write must never depend on yfinance),
    and an empty/whitespace sector normalizes to None."""
    try:
        fundamentals = await market_data.get_fundamentals(ticker)
        sector = fundamentals.company.sector
        if sector is None:
            return None
        return sector.strip() or None
    except Exception:
        logger.warning(
            "portfolio: failed to fetch sector for %s, storing None",
            ticker,
            exc_info=True,
        )
        return None


def positions_to_exposures(
    positions: list[PositionPayload], prices: dict[str, Decimal]
) -> list[PositionExposure]:
    """`PositionPayload`s plus resolved prices -> `PositionExposure`s. A
    ticker missing from `prices` (failed quote) falls back to its own
    average cost basis -- never dropped, unlike `get_portfolio`'s None
    price fields -- matching the legacy risk-dashboard router's position
    fetch. A position whose persisted sector is NULL stays in the
    "Unknown" dashboard bucket."""
    return [
        PositionExposure(
            symbol=position.ticker,
            shares=float(position.shares),
            cost_basis=float(position.average_cost_basis),
            current_price=float(prices.get(position.ticker, position.average_cost_basis)),
            sector=position.sector or "Unknown",
        )
        for position in positions
    ]


def get_risk_dashboard(
    positions: list[PositionPayload],
    prices: dict[str, Decimal],
    settings: PortfolioSettings,
) -> RiskDashboard:
    exposures = positions_to_exposures(positions, prices)
    return risk.compute_dashboard(exposures, settings)


def check_position_risk(
    positions: list[PositionPayload],
    prices: dict[str, Decimal],
    ticker: str,
    shares: float,
    entry_price: float,
    settings: PortfolioSettings,
    new_sector: str | None = None,
) -> PositionRiskCheck:
    exposures = positions_to_exposures(positions, prices)
    return risk.check_position_risk(exposures, ticker, shares, entry_price, settings, new_sector)


async def detect_market_regime(
    market_data: "PortfolioMarketDataSource", settings: PortfolioSettings
) -> str:
    """SPY-based market regime, defaulting to
    `settings.risk_regime_default_fallback` on any fetch/data failure --
    matching the legacy router's `except Exception: regime = "bull"`."""
    start = date.today() - timedelta(days=settings.risk_regime_lookback_days)
    try:
        frame = await market_data.get_price_history("SPY", start, None)
    except Exception:
        logger.warning(
            "portfolio: SPY history fetch failed, defaulting regime to %s",
            settings.risk_regime_default_fallback,
            exc_info=True,
        )
        return settings.risk_regime_default_fallback

    if frame.empty or "Close" not in frame.columns:
        return settings.risk_regime_default_fallback

    classification = risk.classify_regime(frame["Close"].dropna(), settings.risk_regime_default_vix)
    return str(classification["regime"])


async def get_regime_adjusted_sizing(
    market_data: "PortfolioMarketDataSource",
    settings: PortfolioSettings,
    account_size: float,
    entry_price: float,
    stop_loss: float,
    risk_pct: float,
) -> RegimeAdjustedSizing:
    risk.validate_regime_sizing_inputs(account_size, entry_price, stop_loss, risk_pct)
    regime = await detect_market_regime(market_data, settings)
    return risk.regime_adjusted_size(
        account_size, entry_price, stop_loss, risk_pct, regime, settings
    )


def get_risk_alerts(
    positions: list[PositionPayload],
    prices: dict[str, Decimal],
    settings: PortfolioSettings,
) -> RiskAlertsResult:
    exposures = positions_to_exposures(positions, prices)
    alerts = risk.generate_alerts(exposures, settings)
    return RiskAlertsResult(alert_count=len(alerts), alerts=alerts, position_count=len(exposures))


async def get_historical_var(
    market_data: "PortfolioMarketDataSource",
    positions: list[PositionPayload],
    window_days: int = 30,
    confidence: float = 0.95,
) -> float:
    """Compute Historical VaR from portfolio positions.

    Args:
        market_data: market data source for fetching price history
        positions: list of position payloads
        window_days: lookback window for price history (default 30 days)
        confidence: confidence level (0.95 = 95%)

    Returns:
        VaR as positive float (loss amount)
    """
    if not positions:
        return 0.0

    # Compute portfolio value weights
    total_value = sum(
        float(pos.shares) * float(pos.average_cost_basis) for pos in positions
    )
    if total_value == 0:
        return 0.0

    weights = {
        pos.ticker: float(pos.shares) * float(pos.average_cost_basis) / total_value
        for pos in positions
    }

    # Fetch price history for each position
    position_returns: dict[str, pd.Series] = {}
    end_date = date.today()
    start_date = end_date - timedelta(days=window_days)

    for pos in positions:
        history = await market_data.get_price_history(
            pos.ticker, start_date, end_date
        )
        if history is None or len(history) < 10:
            continue  # skip if insufficient data

        # Compute daily returns
        returns = history["Close"].pct_change().dropna()
        if len(returns) > 0:
            position_returns[pos.ticker] = returns

    if not position_returns:
        return 0.0

    # Align returns and compute VaR
    return risk.compute_historical_var(position_returns, weights, confidence)


async def get_beta_exposure(
    market_data: "PortfolioMarketDataSource",
    positions: list[PositionPayload],
    benchmark: Literal["TAIEX", "SPY"] = "TAIEX",
) -> dict[str, Any]:
    """Compute beta-weighted delta for portfolio.

    Args:
        market_data: market data source for fetching price history
        positions: list of position payloads
        benchmark: "TAIEX" (default, 台股加權指數) or "SPY" (美股 S&P 500)

    Returns:
        dict with keys:
        - portfolio_beta: float, weighted average beta
        - position_betas: dict[str, float], beta per position
        - benchmark: str, the benchmark symbol used ("TAIEX" or "SPY")
    """
    if not positions:
        return {
            "portfolio_beta": 0.0,
            "position_betas": {},
            "benchmark": benchmark,
        }

    # Compute portfolio value weights
    total_value = sum(
        float(pos.shares) * float(pos.average_cost_basis) for pos in positions
    )
    if total_value == 0:
        return {
            "portfolio_beta": 0.0,
            "position_betas": {},
            "benchmark": benchmark,
        }

    weights = {
        pos.ticker: float(pos.shares) * float(pos.average_cost_basis) / total_value
        for pos in positions
    }

    # Fetch benchmark history
    end_date = date.today()
    start_date = end_date - timedelta(days=90)

    if benchmark == "TAIEX":
        market_history = await _fetch_taiex_history(start_date, end_date)
    else:
        # SPY via yfinance or market_data source
        market_history = await _fetch_spy_history(market_data, start_date, end_date)

    if market_history is None or len(market_history) < 10:
        return {
            "portfolio_beta": 0.0,
            "position_betas": {},
            "benchmark": benchmark,
        }

    market_returns = market_history["Close"].pct_change().dropna()

    # Fetch position histories and compute betas
    position_returns: dict[str, pd.Series] = {}
    for pos in positions:
        history = await market_data.get_price_history(
            pos.ticker, start_date, end_date
        )
        if history is None or len(history) < 10:
            continue

        returns = history["Close"].pct_change().dropna()
        if len(returns) > 0:
            position_returns[pos.ticker] = returns

    if not position_returns:
        return {
            "portfolio_beta": 0.0,
            "position_betas": {},
            "benchmark": benchmark,
        }

    # Compute betas
    betas = risk.compute_beta_weights(position_returns, market_returns)
    portfolio_beta = risk.compute_portfolio_beta(betas, weights)

    return {
        "portfolio_beta": portfolio_beta,
        "position_betas": betas,
        "benchmark": benchmark,
    }


async def _fetch_taiex_history(start_date: date, end_date: date) -> pd.DataFrame | None:
    """Fetch TAIEX (加權指數) history and convert to DataFrame.
    
    Returns DataFrame with columns: Open, High, Low, Close and DatetimeIndex.
    """
    try:
        from bawan.sources.twse.mi_5mins_hist import taiex_history
        from bawan.platform.api_client import TWSEAPIClient
        
        client = TWSEAPIClient.get_instance()
        
        # Fetch history for each month in the range
        all_days = []
        current = start_date
        while current <= end_date:
            date_str = current.strftime("%Y%m%d") + "01"  # First day of month
            month_data = taiex_history(client, date_str)
            if month_data and month_data.days:
                for day in month_data.days:
                    if start_date <= day.day <= end_date:
                        all_days.append({
                            "date": day.day,
                            "open": float(day.open) if day.open else None,
                            "high": float(day.high) if day.high else None,
                            "low": float(day.low) if day.low else None,
                            "close": float(day.close) if day.close else None,
                        })
            # Move to next month
            if current.month == 12:
                current = current.replace(year=current.year + 1, month=1)
            else:
                current = current.replace(month=current.month + 1)
        
        if not all_days:
            return None
        
        # Convert to DataFrame
        df = pd.DataFrame(all_days)
        df["date"] = pd.to_datetime(df["date"])
        df.set_index("date", inplace=True)
        df.sort_index(inplace=True)
        
        return df
    except Exception as e:
        logger.warning("portfolio: failed to fetch TAIEX history: %s", e)
        return None


async def _fetch_spy_history(
    market_data: "PortfolioMarketDataSource", start_date: date, end_date: date
) -> pd.DataFrame | None:
    """Fetch SPY history via yfinance.
    
    Returns DataFrame with columns: Open, High, Low, Close and DatetimeIndex.
    """
    try:
        import yfinance as yf
        
        # Convert dates to string format for yfinance
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = (end_date + timedelta(days=1)).strftime("%Y-%m-%d")  # yfinance end is exclusive
        
        # Fetch SPY data
        spy = yf.Ticker("SPY")
        df = spy.history(start=start_str, end=end_str)
        
        if df.empty:
            return None
        
        # Standardize column names to match expected format
        df.columns = [col.title() for col in df.columns]
        
        return df
    except Exception as e:
        logger.warning("portfolio: failed to fetch SPY history via yfinance: %s", e)
        return None
