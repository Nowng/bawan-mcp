"""Real-time stock quote tool from mis.twse.com.tw."""

from typing import List, Optional
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from ...platform.api_client import TWSEAPIClient
from ...platform.decorators import handle_api_errors
from ...sources.mis.stock_info import realtime_quotes


def _num(value) -> str:
    """Render a parsed quote field the way the reference printed it: '-' when MIS sent no number."""
    return "-" if value is None else str(value)


def register_tools(mcp: FastMCP, client: Optional[TWSEAPIClient] = None) -> None:
    """Register real-time quote tools."""
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    @handle_api_errors()
    def get_realtime_quote(stock_nos: List[str]) -> str:
        """查詢台灣股票盤中即時報價（目前股價），支援同時查詢多支股票。
        上市股與上櫃股皆可查，系統自動判斷前綴。
        盤後回傳最後成交價。

        回傳：每支股票的即時報價：代號、名稱、成交價、開盤、最高、最低、昨收、成交量、漲跌、漲跌幅、時間

        Args:
            stock_nos: 股票代號列表，例如 ["2330", "0050", "2317"]
        """
        if not stock_nos:
            raise ToolError("請提供至少一個股票代號")
        # Fetch+parse (tse_ prefix first, placeholder filtering, otc_ retry for misses) is
        # delegated to the B7 MIS client, per the porting plan:
        # bawan/sources/mis/stock_info.realtime_quotes.
        quotes = realtime_quotes(_client, stock_nos)

        if not quotes:
            return f"查無 {', '.join(stock_nos)} 的即時報價資料"

        lines = [f"【即時報價】（共 {len(quotes)} 支）\n"]

        for quote in quotes:
            code = quote.code
            name = quote.name
            price = quote.price              # 成交價
            open_p = quote.open              # 開盤價
            high = quote.high                # 最高價
            low = quote.low                  # 最低價
            prev_close = quote.prev_close    # 昨收價
            volume = quote.volume            # 成交量（張）
            timestamp = quote.time           # 最後成交時間
            date_ = quote.date               # 日期
            upper = quote.upper              # 漲停價
            lower = quote.lower              # 跌停價
            market = quote.market            # 上市 / 上櫃

            # Calculate change and change%
            change_str = ""
            if price is not None and prev_close is not None:
                try:
                    p = float(price)
                    y = float(prev_close)
                    change = p - y
                    change_pct = (change / y) * 100 if y != 0 else 0
                    sign = "+" if change >= 0 else ""
                    change_str = f" | 漲跌: {sign}{change:.2f} ({sign}{change_pct:.2f}%)"
                except (ValueError, ZeroDivisionError):
                    pass

            lines.append(
                f"{code} {name} [{market}] | "
                f"成交: {_num(price)} | 開: {_num(open_p)} | 高: {_num(high)} | 低: {_num(low)} | "
                f"昨收: {_num(prev_close)} | 量: {_num(volume)}張{change_str} | "
                f"漲停: {_num(upper)} | 跌停: {_num(lower)} | {date_} {timestamp}"
            )

            # Best 5 bid/ask prices
            asks = quote.asks
            ask_vols = quote.ask_volumes
            bids = quote.bids
            bid_vols = quote.bid_volumes

            if asks and asks[0]:
                ask_parts = [f"{p}({v}張)" for p, v in zip(asks, ask_vols, strict=False) if p]
                lines.append(f"  賣五檔: {' / '.join(ask_parts)}")
            if bids and bids[0]:
                bid_parts = [f"{p}({v}張)" for p, v in zip(bids, bid_vols, strict=False) if p]
                lines.append(f"  買五檔: {' / '.join(bid_parts)}")

        return "\n".join(lines)
