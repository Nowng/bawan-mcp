"""bawan.analyst — 法人預估共識工具（第三方彙總預估）。

資料來源：Yahoo Finance quoteSummary v10（bawan.sources.yahoo_analyst）。
注意：這是第三方彙總，非交易所/券商官方資料，僅供參考；輸出恆附來源標註與查詢時間。
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from bawan.platform.decorators import handle_api_errors
from bawan.platform.errors import InvalidArgument
from bawan.sources.yahoo_analyst import AnalystConsensus, YahooAnalystClient

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient
    from bawan.platform.registry import ToolRegistrar

logger = logging.getLogger(__name__)

__all__ = ["format_consensus", "get_consensus_text", "register_tools"]

# Yahoo recommendationKey → 繁中；1=最強買進 … 5=最強賣出
_RATING_ZH = {
    "strong_buy": "強烈買進",
    "buy": "買進",
    "hold": "持有",
    "sell": "賣出",
    "strong_sell": "強烈賣出",
}

_PERIOD_ZH = {"0q": "本季", "+1q": "下季", "0y": "本年", "+1y": "下一年"}


def _q2(value: Decimal | None) -> str:
    """Quantize to two decimals; None → em dash（缺欄位不補 0）."""
    if value is None:
        return "—"
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def format_consensus(c: AnalystConsensus) -> str:
    """繁中格式化（純函數，可測）：來源標註＋覆蓋人數/評等/目標價/EPS＋查詢時間。"""
    lines = [
        f"【{c.symbol}】法人預估共識",
        "來源：Yahoo Finance（第三方彙總，非官方資料，僅供參考）",
        "",
    ]
    if c.analyst_count is not None:
        lines.append(f"覆蓋分析師：{c.analyst_count} 人")
    if c.recommendation_key:
        zh = _RATING_ZH.get(c.recommendation_key, c.recommendation_key)
        if c.recommendation_mean is not None:
            mean = c.recommendation_mean.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            lines.append(f"整體評等：{zh}（均值 {mean}／5，1=最強買進…5=最強賣出）")
        else:
            lines.append(f"整體評等：{zh}")
    if c.distribution is not None:
        d = c.distribution
        lines.append(
            f"評等分布（近月）：強烈買進 {d.strong_buy}｜買進 {d.buy}｜持有 {d.hold}｜"
            f"賣出 {d.sell}｜強烈賣出 {d.strong_sell}"
        )
    lines.append("")
    currency = c.currency or ""
    targets = (c.target_mean, c.target_median, c.target_high, c.target_low)
    if any(t is not None for t in targets):
        lines.append(
            f"目標價（{currency}）：平均 {_q2(c.target_mean)}｜中位數 {_q2(c.target_median)}｜"
            f"最高 {_q2(c.target_high)}｜最低 {_q2(c.target_low)}"
        )
    if c.current_price is not None:
        upside = ""
        if c.target_mean is not None and c.current_price != 0:
            pct = (c.target_mean / c.current_price - 1) * 100
            upside = f" → 隱含空間 {pct:+.1f}%"
        lines.append(f"現價：{_q2(c.current_price)}{upside}")
    if c.eps_estimates:
        lines.append("")
        lines.append(f"EPS 預估（{currency}）：")
        for e in c.eps_estimates:
            label = _PERIOD_ZH.get(e.period, e.period)
            analysts = (
                f"（{e.number_of_analysts} 位分析師）" if e.number_of_analysts is not None else ""
            )
            lines.append(f"  {label}（{e.period}）：平均 {_q2(e.avg)}{analysts}")
    lines.append("")
    stamped = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines.append(f"查詢時間：{stamped}（伺服器端快取最長 24 小時）")
    return "\n".join(lines)


def get_consensus_text(client: YahooAnalystClient, symbol: str) -> str:
    """核心邏輯（抽出供測試）：查共識並格式化；查無 → 中文 InvalidArgument。"""
    bare = symbol.strip()
    if not bare:
        raise InvalidArgument("請輸入股票代號（例如 2330 或 00713B）")
    consensus = client.get_consensus(bare)
    if consensus is None:
        raise InvalidArgument(
            f"Yahoo 查無此代號「{bare}」的法人預估資料，請確認上市／上櫃狀態是否正確"
        )
    return format_consensus(consensus)


def register_tools(registrar: ToolRegistrar, client: TWSEAPIClient | None = None) -> None:
    """Register the get_analyst_consensus tool (bawan convention: register_tools(registrar, client))."""
    consensus_client = YahooAnalystClient(api_client=client)

    @registrar.tool
    @handle_api_errors()
    def get_analyst_consensus(symbol: str) -> str:
        """查詢個股法人預估共識：分析師目標價、評等分布、分期 EPS 預估。

        資料來源為 Yahoo Finance 第三方彙總（非交易所官方資料），僅供參考。
        代號規則：上市（例 2330）與上櫃（例 3529）自動偵測；含字母代號原樣使用（例 00713B）。
        """
        return get_consensus_text(consensus_client, symbol)
