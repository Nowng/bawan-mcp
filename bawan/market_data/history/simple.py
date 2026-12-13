"""Historical daily OHLCV data for individual stocks.

D3 port of five ``TWSEMCPServer/tools/history`` simple-history references, merged into one module
(D4 precedent):

- ``stock_day.py`` → ``register_stock_day_tools`` → ``get_stock_history``
- ``stock_day_avg.py`` → ``register_stock_day_avg_tools`` → ``get_stock_monthly_average``
- ``taiex_index_history.py`` → ``register_taiex_index_history_tools`` → ``get_taiex_index_history``
- ``market_turnover.py`` → ``register_market_turnover_tools`` → ``get_market_turnover_history``
- ``bwibbu_all.py`` → ``register_bwibbu_all_tools`` → ``get_stock_valuation_ratios``

Each renamed ``register_*`` body is the reference ``register_tools`` body verbatim (only the ``def``
line renamed); ``register_tools`` at the tail delegates to all five.
"""

from datetime import datetime
from typing import Optional
from fastmcp import FastMCP
from ...platform.api_client import TWSEAPIClient
from ...platform.formatters import plain, printed
from ...platform.pagination import DEFAULT_DISPLAY_LIMIT, Page
from ...platform.params import Limit, Offset, RequiredTradingDate, TradingDate
from ...platform.decorators import handle_api_errors
from ...platform.date_helper import roc_day
from ...sources.twse.stock_day import stock_day_month
from ...sources.twse.stock_day_avg import AVERAGE_LABEL, monthly_closes
from ...sources.twse.mi_5mins_hist import taiex_history
from ...sources.twse.fmtqik import market_turnover
from ...sources.twse.bwibbu_d import valuation_ratios


def _text(value) -> str:
    """A number as TWSE prints it without thousands separators; "--" where it has none."""
    return "--" if value is None else str(value)


def register_stock_day_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register historical stock day tools."""
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_stock_history(stock_no: str, date: RequiredTradingDate) -> str:
        """查詢台灣上市股票歷史日K資料（歷史股價、K線）。
        一次回傳指定月份的每日 OHLCV 資料，從 2010 年至今皆可查。

        回傳：該月份每日交易資料，含日期(西元)、開盤價、最高價、最低價、收盤價、成交量、成交金額

        Args:
            stock_no: 股票代號，例如 "2330"（台積電）、"0050"（元大台灣50）
            date: 欲查詢的月份，格式 西元 YYYYMMDD（日期隨意，例如 "20250101" 查 2025 年 1 月整月）
        """
        day = datetime.strptime(date, "%Y%m%d")

        month = stock_day_month(_client, stock_no.strip(), day.year, day.month)
        if month is None:
            return f"查無 {stock_no} 在 {date} 的交易資料，請確認該日期為交易日（非假日或週末）"

        lines = [f"【{month.title or f'{stock_no} 歷史日K'}】\n"]
        for row in month.rows:
            lines.append(
                f"日期: {row.day.isoformat()} | 開: {_text(row.open)} | 高: {_text(row.high)} | "
                f"低: {_text(row.low)} | 收: {_text(row.close)} | 漲跌: {row.change} | "
                f"成交量: {_text(row.volume)} | 成交金額: {_text(row.value)} | 筆數: {_text(row.transactions)}"
            )

        return "\n".join(lines)


def register_stock_day_avg_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register stock monthly average tools."""
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_stock_monthly_average(stock_no: str, date: TradingDate = "") -> str:
        """查詢上市個股當月每日收盤價及月平均收盤價：預設本月，也可查任意過去月份，適合評估月線趨勢。

        回傳：該月份每個交易日的收盤價，以及月平均收盤價

        Args:
            stock_no: 股票代號，例如 "2330"
            date: 查詢月份 西元 YYYYMMDD（日期隨意，例如 "20250101" 查 2025 年 1 月；留空＝本月）
        """
        month = monthly_closes(_client, stock_no, date)
        date = date or (month.date if month else "") or "本月"

        if month is None:
            return f"查無 {stock_no} 在 {date} 的月均價資料，請確認該日期為交易日（非假日或週末）"
        if not month.closes and month.average is None:
            return f"查無 {stock_no} 在 {date[:6]} 的月均價資料"

        lines = [f"【{month.title or f'{stock_no} 月均價'}】\n"]
        lines += [f"日期: {c.day:%Y-%m-%d} | 收盤價: {printed(c.close)}" for c in month.closes]
        if month.average is not None:
            lines.append(f"{AVERAGE_LABEL}: {plain(month.average)}")  # TWSE prints it without thousands separators
        return "\n".join(lines)


def register_taiex_index_history_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register TAIEX daily OHLC history tools."""
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_taiex_index_history(date: TradingDate = "") -> str:
        """查詢發行量加權股價指數（大盤）每日開高低收：預設本月，也可查任意過去月份。
        與個股的 get_stock_history 對應，但查的是大盤指數本身，適合大盤走勢/K線分析。

        回傳：該月份每個交易日的加權指數開盤、最高、最低、收盤指數

        Args:
            date: 欲查詢的月份，格式 西元 YYYYMMDD（日期隨意，例如 "20260601" 查 2026 年 6 月整月；留空＝本月）
        """
        month = taiex_history(_client, date)
        date = date or (month.date if month else "") or "本月"

        if month is None:
            return f"查無 {date[:6]} 的加權指數歷史資料，請確認日期是否有效"
        if not month.days:
            return f"查無 {date[:6]} 的加權指數歷史資料"

        lines = [f"【{month.title or f'{date[:6]} 發行量加權股價指數歷史資料'}】\n"]
        for d in month.days:
            lines.append(f"{roc_day(d.day)} | 開:{printed(d.open)} 高:{printed(d.high)} 低:{printed(d.low)} "
                         f"收:{printed(d.close)}")

        return "\n".join(lines)


def register_market_turnover_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register TWSE market turnover history tools."""
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_market_turnover_history(date: TradingDate = "") -> str:
        """查詢台灣上市市場每日成交量值（成交量、成交值，觀察量能）與發行量加權股價指數。
        回傳指定月份每一個交易日的市場成交股數、成交金額、成交筆數、加權指數收盤與漲跌點數。
        與 get_daily_market_trading_info（openapi 版）不同：openapi 版只回傳最近約 12 個交易日的
        滾動視窗，無法指定過去月份；此工具可查任意過去月份。

        回傳：該月份每個交易日的成交股數、成交金額、成交筆數、加權指數、漲跌點數

        Args:
            date: 欲查詢的月份，格式 西元 YYYYMMDD（日期隨意，例如 "20260601" 查 2026 年 6 月整月；留空＝本月）
        """
        month = market_turnover(_client, date)
        date = date or (month.date if month else "") or "本月"

        if month is None:
            return f"查無 {date[:6]} 的市場成交資訊，請確認日期是否有效"
        if not month.days:
            return f"查無 {date[:6]} 的市場成交資訊"

        lines = [f"【{month.title or f'{date[:6]} 市場成交資訊'}】\n"]
        for d in month.days:
            lines.append(
                f"{roc_day(d.day)} | 加權指數:{printed(d.index)}（{printed(d.change)}）| 成交量:{printed(d.volume)} | "
                f"成交金額:{printed(d.value)} | 筆數:{printed(d.transactions)}"
            )

        return "\n".join(lines)


def register_bwibbu_all_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register market valuation tools."""
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_stock_valuation_ratios(date: TradingDate = "", stock_no: str = "", name: str = "",
                                   limit: Limit = DEFAULT_DISPLAY_LIMIT, offset: Offset = 0) -> str:
        """查詢上市股票本益比（P/E、PER）、殖利率、股價淨值比（P/B、PBR）：預設最新交易日，也可指定過去日期。
        可查單一個股，或全市場清單用於篩選低估值個股、比較產業估值水位。

        回傳：每支股票的代號、名稱、收盤價、本益比、殖利率(%)、股利年度、股價淨值比、財報年/季

        Args:
            date: 查詢日期 西元 YYYYMMDD（選填，留空＝最新交易日）
            stock_no: 股票代號（選填），指定則只回傳該股票
            name: 股票名稱關鍵字（選填）
            limit: 回傳筆數上限（預設 50）。全市場逾 1000 檔，未分頁的完整輸出逾 60KB
            offset: 跳過前 N 筆（預設 0，搭配 limit 分頁）
        """
        report = valuation_ratios(_client, date)
        label = date or "最新交易日"
        if not report.found:
            reason = report.stat or "請確認該日期為交易日（非假日或週末）"
            return f"查無 {label} 的估值資料：{reason}"

        # The endpoint echoes back the date it actually served. Never relabel a
        # different day's data with the requested date.
        served_date = report.date or date
        if date and served_date != date:
            return (
                f"查無 {date} 的估值資料，來源實際回傳的是 {served_date} 的資料，"
                f"請改用 {served_date} 查詢，或確認 {date} 為交易日。"
            )

        data = report.valuations
        if not data:
            return f"查無 {label} 的估值資料"

        if stock_no:
            data = [v for v in data if v.code == stock_no.strip()]
            if not data:
                return f"查無股票代號 {stock_no} 在 {served_date} 的估值資料"
        if name:
            data = [v for v in data if name in v.name]
            if not data:
                return f"查無名稱包含「{name}」的股票在 {served_date} 的估值資料"

        paged = Page(limit, offset).take(data)
        if paged.past_end:
            return paged.out_of_range(f"{served_date} 的估值資料")

        title = report.title or f"全市場估值資料 - {served_date}"
        span = f"，{paged.span()}" if paged.span() else ""
        lines = [f"【{title}】（共 {paged.total} 筆{span}）\n"]
        for v in paged.rows:
            lines.append(
                f"{v.code} {v.name} | 收盤價: {printed(v.close, '-')} | 本益比: {printed(v.pe, '-')} | "
                f"殖利率: {printed(v.dividend_yield, '-')}%（股利年度 {v.dividend_year or '-'}）| "
                f"股價淨值比: {printed(v.pb, '-')}（財報 {v.fiscal or '-'}）"
            )

        if paged.more():
            lines.append("\n" + paged.more())
        return "\n".join(lines)


def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register all five simple-history tool sets (D3 merge)."""
    register_stock_day_tools(mcp, client)
    register_stock_day_avg_tools(mcp, client)
    register_taiex_index_history_tools(mcp, client)
    register_market_turnover_tools(mcp, client)
    register_bwibbu_all_tools(mcp, client)
