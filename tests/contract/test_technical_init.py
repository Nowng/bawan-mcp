# P2d port: adapted from maverick-mcp/tests/technical/test_init.py (spec nodes bawan.technical.service, bawan.technical.tool-surface).
# Adaptations per bawan/p2d-porting-contract.md §5: bawan does NOT re-export the domain surface
# from the package root (chips pattern — bawan/chips/__init__.py exports only register_tools),
# so this smoke-tests that every submodule name the wiring depends on actually resolves, and
# adds an end-to-end wiring test through register_tools. No __all__ test applies.
"""Smoke test for bawan.technical's module surface + register_tools wiring.

The wiring in ``bawan/technical/__init__.py`` reaches into ``price_tools``, ``ta_tools``,
``price_adapter`` and ``service``; every name it touches must be importable from the
submodule that defines it, and ``register_tools`` must attach exactly the group's nine
tools (two from price_tools, four from ta_tools, two from the Phase 1a talib_tools —
TA-Lib is installed in the dev venv — and one from the §2C resample_tools) without
fetching anything.
"""

from pydantic import BaseModel

from bawan.platform.registry import ToolRegistrar


def test_import_frame_indicators_from_package():
    from bawan.technical import frame_indicators

    for fn in (
        frame_indicators.sma,
        frame_indicators.ema,
        frame_indicators.rsi,
        frame_indicators.macd,
        frame_indicators.atr,
        frame_indicators.bollinger,
        frame_indicators.stochastic,
        frame_indicators.adx,
    ):
        assert callable(fn)


def test_import_analysis_functions_from_package():
    from bawan.technical import analysis

    for fn in (
        analysis.analyze_rsi,
        analysis.analyze_macd,
        analysis.analyze_stochastic,
        analysis.analyze_bollinger,
        analysis.analyze_volume,
        analysis.analyze_trend,
        analysis.support_resistance,
        analysis.generate_outlook,
    ):
        assert callable(fn)


def test_import_service_and_tool_wiring_from_package():
    from bawan.technical import ta_tools
    from bawan.technical.service import TechnicalService

    assert callable(TechnicalService)
    assert callable(ta_tools.configure)
    assert callable(ta_tools.register)


def test_import_types_from_package():
    from bawan.technical.types import (
        BollingerAnalysis,
        FullTechnicalAnalysis,
        LevelsResult,
        MACDAnalysis,
        RSIAnalysis,
        StochasticAnalysis,
        TrendAnalysis,
        VolumeAnalysis,
    )

    for model in (
        RSIAnalysis,
        MACDAnalysis,
        StochasticAnalysis,
        BollingerAnalysis,
        VolumeAnalysis,
        TrendAnalysis,
        LevelsResult,
        FullTechnicalAnalysis,
    ):
        assert issubclass(model, BaseModel)


def test_import_settings_accessor_from_package():
    from bawan.technical.config import get_technical_settings

    assert callable(get_technical_settings)


def test_register_tools_wires_all_ten_group_tools():
    from fastmcp import FastMCP

    from bawan.technical import register_tools

    class _FakeClient:  # register_tools never calls it; PriceHistoryAdapter only stores it
        pass

    mcp = FastMCP("test")
    register_tools(ToolRegistrar(mcp), client=_FakeClient())

    import asyncio

    registered = asyncio.run(mcp.list_tools())
    assert {tool.name for tool in registered} == {
        "get_adjusted_price_history",
        "get_technical_indicators",
        "technical_get_rsi_analysis",
        "technical_get_macd_analysis",
        "technical_get_support_resistance",
        "technical_get_full_technical_analysis",
        "technical_detect_patterns",
        "technical_indicator_info",
        "technical_compute_indicator",
        "technical_resample",
    }
