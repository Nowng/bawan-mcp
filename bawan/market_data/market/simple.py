"""Simple market tools — thin ports of four TWSEMCPServer reference modules.

Each ``register_*_tools`` function below is the verbatim body of one reference module's
``register_tools`` (only the ``from`` lines remapped per the P2a-D import-mapping table, and
the function renamed because all four references export the same name ``register_tools``):

- ``register_foreign_tools``           <- ``tools/market/foreign.py``
- ``register_dividend_schedule_tools`` <- ``tools/trading/dividend_schedule.py``
- ``register_etf_tools``               <- ``tools/trading/etf.py``
- ``register_other_tools``             <- ``tools/other.py``
"""

from typing import Optional
from fastmcp import FastMCP
from ...platform.api_client import TWSEAPIClient
from ...platform.decorators import handle_api_errors
from ...platform.factory import MSG_NO_DATA
from ...platform.formatters import (
    create_simple_list_formatter,
    format_list_response,
    format_multiple_records,
    format_properties_with_values_multiline,
)


def register_foreign_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    # Use injected client or fallback to singleton
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_foreign_investment_by_industry() -> str:
        """查詢集中市場外資及陸資投資類股持股比率表（最新一日，產業別匯總）。
        個股外資持股與持股排行請用 get_foreign_holdings。

        回傳各產業的公司家數、總發行股數、外資持有股數及持股比率。
        """
        data = _client.fetch_data("/fund/MI_QFIIS_cat")
        return format_multiple_records(data) if data else ""


def register_dividend_schedule_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    # Use injected client or fallback to singleton
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_dividend_rights_schedule(code: str = "") -> str:
        """查詢上市股票除權除息預告表：即將除權息的日期（除息日、除權日）、現金股利與配股率。

        Args:
            code: 股票代號（選填）。若指定則只回傳該公司的除權息資訊。
        """
        if code:
            data = _client.fetch_company_data("/exchangeReport/TWT48U_ALL", code)
            return format_properties_with_values_multiline(data) if data else ""
        else:
            data = _client.fetch_data("/exchangeReport/TWT48U_ALL")
            return format_multiple_records(data) if data else ""


def register_etf_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    # Use injected client or fallback to singleton
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_etf_regular_investment_ranking() -> str:
        """查詢定期定額交易戶數統計排行月報表。"""
        data = _client.fetch_data("/ETFReport/ETFRank")
        return format_multiple_records(data) if data else ""


def register_other_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register other tools with the MCP instance."""
    
    # Use injected client or fallback to singleton
    _client = client or TWSEAPIClient.get_instance()
    
    @mcp.tool
    @handle_api_errors()
    def get_central_depository_bond_redemption() -> str:
        """查詢中央登錄公債補息資料表。"""
        data = _client.fetch_data("/exchangeReport/BFI61U")
        if not data:
            return MSG_NO_DATA.format(data_type="中央登錄公債補息")
        
        formatter = create_simple_list_formatter("Name", "Code", "StartingDate")
        return format_list_response(data, "中央登錄公債補息資料", formatter)

    @mcp.tool
    @handle_api_errors()
    def get_market_holiday_schedule() -> str:
        """查詢有價證券集中交易市場開（休）市日期：全年的休市日（國定假日等）與說明。"""
        data = _client.fetch_data("/holidaySchedule/holidaySchedule")
        if not data:
            return MSG_NO_DATA.format(data_type="有價證券集中交易市場開（休）市日期")
        
        def formatter(item):
            name = item.get("Name", "N/A")
            date = item.get("Date", "N/A")
            weekday = item.get("Weekday", "N/A")
            description = item.get("Description", "N/A")
            return f"- {date} ({weekday}) {name}: {description}\n"
        
        return format_list_response(data, "有價證券集中交易市場開（休）市日期", formatter, limit=50)


def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register the simple market tools (thin ports of four reference modules)."""
    register_foreign_tools(mcp, client)
    register_dividend_schedule_tools(mcp, client)
    register_etf_tools(mcp, client)
    register_other_tools(mcp, client)