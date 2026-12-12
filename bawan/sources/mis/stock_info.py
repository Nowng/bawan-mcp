"""MIS realtime stock-quote source client (bawan/sources/mis/stock_info.py).

Faithful port of the fetch+parse layer of ``TWSEMCPServer/tools/realtime/stock_info.py``.
Presentation (change/change_pct, five-level order-book formatting) belongs to the tool layer.

Spec: bawan.marketdata.realtime-quote.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from ...platform.parse import decimal_or_none, int_or_none

MIS_URL = "https://mis.twse.com.tw/stock/api/getStockInfo.jsp"
SOURCE = "MIS 即時報價"


@dataclass(frozen=True)
class Quote:
    """One stock's realtime quote, parsed from a MIS ``msgArray`` item.

    Raw upstream fields only; derived values (change, change%) are computed downstream.
    """

    code: str
    name: str
    price: Optional[Decimal]  # z 成交價
    open: Optional[Decimal]  # o 開盤價
    high: Optional[Decimal]  # h 最高價
    low: Optional[Decimal]  # l 最低價
    prev_close: Optional[Decimal]  # y 昨收價
    upper: Optional[Decimal]  # u 漲停價
    lower: Optional[Decimal]  # w 跌停價
    volume: Optional[int]  # v 成交量（張）
    date: str  # d 日期
    time: str  # t 最後成交時間
    market: str  # 上市 / 上櫃
    asks: Tuple[str, ...]  # a 賣價五檔
    ask_volumes: Tuple[str, ...]  # f 賣量五檔
    bids: Tuple[str, ...]  # b 買價五檔
    bid_volumes: Tuple[str, ...]  # g 買量五檔


def _levels(raw: Any) -> Tuple[str, ...]:
    """Mirror the reference ``item.get(x, "").rstrip("_").split("_")`` exactly.

    A trailing-separator string such as ``"2440.5_2441.0_"`` becomes a 2-tuple; an
    empty/missing value yields ``("",)`` — the reference relies on an ``asks[0]``
    truthiness guard downstream, which this preserves.
    """
    return tuple(str(raw or "").rstrip("_").split("_"))


def _to_quote(item: Dict[str, Any]) -> Quote:
    return Quote(
        code=item.get("c", "?"),
        name=item.get("n", "?"),
        price=decimal_or_none(item.get("z")),
        open=decimal_or_none(item.get("o")),
        high=decimal_or_none(item.get("h")),
        low=decimal_or_none(item.get("l")),
        prev_close=decimal_or_none(item.get("y")),
        upper=decimal_or_none(item.get("u")),
        lower=decimal_or_none(item.get("w")),
        volume=int_or_none(item.get("v")),
        date=str(item.get("d", "-")),
        time=str(item.get("t", "-")),
        market="上市" if item.get("ex") == "tse" else "上櫃",
        asks=_levels(item.get("a")),
        ask_volumes=_levels(item.get("f")),
        bids=_levels(item.get("b")),
        bid_volumes=_levels(item.get("g")),
    )


def realtime_quotes(client: Any, stock_nos: List[str]) -> List[Quote]:
    """Fetch realtime quotes for ``stock_nos``, retrying misses via the OTC prefix.

    Faithful port of the reference flow: try ``tse_`` for every code, drop the MIS
    placeholder objects (``{"c": ""}``), then retry codes with no usable quote
    (``z == "-"`` and no ``y``) through ``otc_`` and merge the results.
    """
    ex_ch = "|".join(f"tse_{code.strip()}.tw" for code in stock_nos)
    resp = client.fetch_json(MIS_URL, params={"ex_ch": ex_ch, "json": 1, "delay": 0})

    # MIS returns placeholder objects for wrong-prefix/unknown codes; keep only real ones.
    msg_array = [item for item in resp.get("msgArray", []) if item.get("c")]

    found_codes = {item.get("c") for item in msg_array if item.get("z") != "-" or item.get("y")}
    missing = [code.strip() for code in stock_nos if code.strip() not in found_codes]

    if missing:
        otc_resp = client.fetch_json(
            MIS_URL,
            params={"ex_ch": "|".join(f"otc_{code}.tw" for code in missing), "json": 1, "delay": 0},
        )
        msg_array.extend([item for item in otc_resp.get("msgArray", []) if item.get("c")])

    return [_to_quote(item) for item in msg_array]