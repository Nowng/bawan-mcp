"""TPEx (上櫃) tools from www.tpex.org.tw's website JSON endpoints.

The tpex.org.tw/openapi equivalents only return the latest trading day and fewer columns.
The website's own endpoints (``/www/zh-tw/...?response=json``) return the latest day when
``date`` is omitted and accept any past date otherwise, giving OTC stocks the same history
coverage TWSE stocks get from tools/history/. Each is read through its gateway in sources/tpex/.
"""

from typing import Optional
from fastmcp import FastMCP
from ...platform.api_client import TWSEAPIClient
from ...platform.formatters import format_list_response, printed
from ...platform.pagination import DEFAULT_DISPLAY_LIMIT
from ...platform.params import Limit, Offset, RequiredTradingDate, TradingDate
from ...platform.decorators import handle_api_errors
from ...platform.date_helper import roc_date
from ...sources.tpex.margin_balance import otc_margin_balances
from ...sources.tpex.trading_stock import trading_stock_month


def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register TPEx website tools."""
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors(use_code_param=True)
    def get_otc_stock_history(code: str, date: RequiredTradingDate) -> str:
        """查詢上櫃個股「指定月份」的每日成交資訊（日K／K線、歷史股價：開高低收、成交量值）。
        與 get_otc_daily（OpenAPI，僅最新一日）不同，可回溯任意過去月份。
        上市股票請改用 get_stock_history。

        回傳：當月每個交易日的日期、成交張數、成交仟元、開盤、最高、最低、收盤、漲跌、筆數

        Args:
            code: 上櫃股票代號，例如 "6488"
            date: 該月任一天，格式 西元 YYYYMMDD，例如 "20260801"（會回傳 2026 年 8 月整月）
        """
        month = trading_stock_month(_client, code.strip(), int(date[:4]), int(date[4:6]))
        if month is None:
            return f"查無上櫃股票 {code} 在 {date[:6]} 的成交資料（請確認為上櫃股票代號，上市股票請用 get_stock_history）"

        lines = [f"【{code} {month.name} 上櫃個股日成交資訊 {date[:4]}-{date[4:6]}】（共 {len(month.rows)} 個交易日）"]
        for r in month.rows:
            lines.append(
                f"{roc_date(f'{r.day:%Y%m%d}')} | 開:{printed(r.open)} 高:{printed(r.high)} 低:{printed(r.low)} "
                f"收:{printed(r.close)} 漲跌:{r.change} | "
                f"量:{printed(r.lots)}張 值:{printed(r.value_thousands)}仟元 筆數:{printed(r.transactions)}"
            )
        return "\n".join(lines)

    @mcp.tool
    @handle_api_errors()
    def get_otc_margin_balance(date: TradingDate = "", stock_no: str = "", name: str = "",
                               limit: Limit = DEFAULT_DISPLAY_LIMIT, offset: Offset = 0) -> str:
        """查詢上櫃股票融資融券餘額：預設最新交易日，也可回溯任意過去交易日。
        上市股票請改用 get_margin_balance。

        回傳：每支股票的融資（前日餘額/買進/賣出/現償/餘額/使用率/限額）、
        融券（前日餘額/賣出/買進/券償/餘額/使用率）、資券相抵；另附全市場合計

        Args:
            date: 查詢日期，格式 西元 YYYYMMDD，例如 "20260803"（選填，留空＝最新交易日）
            stock_no: 股票代號（選填）
            name: 股票名稱關鍵字（選填）
            limit: 回傳筆數上限（預設 50）
            offset: 跳過前 N 筆（預設 0，搭配 limit 分頁）
        """
        report = otc_margin_balances(_client, date)
        if not report.balances:
            return f"查無 {date or '最新交易日'} 的上櫃融資融券資料，請確認該日期為交易日（非假日或週末）"
        day = report.date or date or "最新交易日"
        rows = [b for b in report.balances
                if (not stock_no or b.code == stock_no.strip()) and (not name or name in b.name)]

        def fmt(b):
            m, s = b.margin, b.short
            return (
                f"{b.code} {b.name} | 融資: 前日{printed(m.previous)} 買{printed(m.buy)} 賣{printed(m.sell)} "
                f"現償{printed(m.repaid)} 餘額{printed(m.balance)} 使用率{printed(m.usage)}% 限額{printed(m.limit)} | "
                f"融券: 前日{printed(s.previous)} 賣{printed(s.sell)} 買{printed(s.buy)} 券償{printed(s.repaid)} "
                f"餘額{printed(s.balance)} 使用率{printed(s.usage)}% | 資券相抵{printed(b.offset)}"
                + (f" | 備註:{b.note}" if b.note else "")
                + "\n"
            )

        body = format_list_response(rows, f" {day} 上櫃融資融券餘額（單位：張）", fmt, limit, offset)
        # 合計張數、融資金額（summary）只在未篩選個股時附上；融資金那列沒有券餘額
        if report.totals and not stock_no and not name:
            body += "\n\n全市場合計: " + " / ".join(
                f"{t.label} 資餘額{printed(t.margin_balance)}"
                + (f" 券餘額{printed(t.short_balance)}" if t.short_balance is not None else "")
                for t in report.totals
            )
        return body
