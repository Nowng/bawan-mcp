"""§3C follow-up：options live-fetch wrapper（FinMind TXO ＋ TAIFEX 標的價）。

把純計算的 options 域接到兩個已驗證資料源（dataprobe 2026-12-18，見
`stock/bawan/p2e-options-dataprobe.md`）：

- 選擇權結算價：FinMind ``TaiwanOptionDaily``（data_id=TXO），Bearer token 取自
  ``FINMIND_API_TOKEN`` 環境變數（與 research 同源；本域**不** import research）。
- 標的期貨結算價 F：TAIFEX ``futures_quotes``（同步、bawan.sources.taifex），僅取
  一般時段，結算價優先、收盤價備援。TAIFEX 不可得時降級。
- F 備援（TAIFEX 缺席）：put-call parity 中位數 ``K + (C-P)·e^{rT}``（TXO 為歐洲式，
  parity 成立）。

到期日慣例（FinMind TXO 實證，dataprobe 2026-12-19）：``contract_date`` token ＝
``YYYYMM`` 月選（当月第三個週三到期）＋ ``YYYYMMW#`` 週選（当月第 # 個週三；W3 不存在，
與月選同日）＋ ``YYYYMMF#`` 週選（当月第 # 個週五）。``contract_month`` 預設取到期日嚴格
的晚於 ``trade_date`` 的最近月選（當日到期者向後滾）；週選 token 可顯式指定（含
``YYYYMMW``／``YYYYMMF`` 群組 token＝該月全部週選）。

本模組為 options 域的 I/O 邊界；計算仍委派給 ``OptionsService``（純計算）。
"""

from __future__ import annotations

import asyncio
import calendar
import logging
import math
import os
import re
import statistics
from datetime import date
from typing import TYPE_CHECKING, Any

from bawan.platform.config import HttpSettings, get_platform_settings
from bawan.platform.http_async import create_client, request_resilient

if TYPE_CHECKING:
    from bawan.platform.api_client import TWSEAPIClient

logger = logging.getLogger(__name__)

_FINMIND_BASE_URL = "https://api.finmindtrade.com"
_DATASET = "TaiwanOptionDaily"
_DATA_ID = "TXO"
_BREAKER_NAME = "finmind_options_daily"
_DEFAULT_TIMEOUT_SECONDS = 30.0

__all__ = [
    "build_live_surface",
    "expiry_from_contract_token",
    "fetch_futures_settlement",
    "fetch_txo_settlements",
    "parity_fallback_f",
    "resolve_contract_month",
    "third_wednesday",
]

# contract_date token：YYYYMM（月選）＋可選後綴 W#/F#（週選）。
_CONTRACT_TOKEN_RE = re.compile(r"^(\d{4})(\d{2})(?:W([1-5])|F([1-5]))?$")


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    """``month`` 的第 ``n`` 個 ``weekday``（weekday：週一=0…週三=2…週五=4）。"""
    last_day = calendar.monthrange(year, month)[1]
    days = [
        date(year, month, day)
        for day in range(1, last_day + 1)
        if date(year, month, day).weekday() == weekday
    ]
    if n > len(days):
        raise ValueError(f"{year:04d}-{month:02d} has no {n}-th weekday-{weekday} day")
    return days[n - 1]


def third_wednesday(year: int, month: int) -> date:
    """TAIFEX 月選到期日：``month`` 的第三個週三。"""
    return _nth_weekday(year, month, 2, 3)


def expiry_from_contract_token(token: str) -> date:
    """contract_date token → 到期日（FinMind TXO 實證對映，dataprobe 2026-12-19）。

    - ``YYYYMM`` → 月選，当月第三個週三（TAIFEX TXO 月選慣例）。
    - ``YYYYMMW#`` → 週選，当月第 # 個週三（W3 不存在：與月選同日）。
    - ``YYYYMMF#`` → 週選，当月第 # 個週五（F 系列＝週五週選，非季選）。

    非法 token（含不帶編號的群組 token ``YYYYMMW``／``YYYYMMF``）擲 ``ValueError``。
    """
    m = _CONTRACT_TOKEN_RE.fullmatch(str(token).strip().upper())
    if not m:
        raise ValueError(f"invalid contract token {token!r}; expected YYYYMM, YYYYMMW# or YYYYMMF#")
    year, month = int(m.group(1)), int(m.group(2))
    if m.group(3):  # W#：第 # 個週三
        return _nth_weekday(year, month, 2, int(m.group(3)))
    if m.group(4):  # F#：第 # 個週五
        return _nth_weekday(year, month, 4, int(m.group(4)))
    return third_wednesday(year, month)  # 月選：第三個週三


def _token_matcher(token: str):
    """contract token → 列過濾 predicate（比對列端大寫 ``contract_date``）。

    - 6 位數 ``YYYYMM`` → 月選（精確比對；含歷史變體 ``YYYYMMF``）。
    - 群組 token ``YYYYMMW``／``YYYYMMF`` → 該月全部週選系列（W1-W5／F1-F5）。
    - 完整 token ``YYYYMMW#``／``YYYYMMF#`` → case-insensitive 精確比對。

    其餘形状擲 ``ValueError``。
    """
    tok = str(token).strip().upper()
    if re.fullmatch(r"\d{6}", tok):
        return lambda cd: cd == tok or cd == tok + "F"
    if re.fullmatch(r"\d{6}[WF]", tok):
        prefix = tok
        return lambda cd: len(cd) == 8 and cd[:7] == prefix and cd[7] in "12345"
    if _CONTRACT_TOKEN_RE.fullmatch(tok):
        return lambda cd: cd == tok
    raise ValueError(
        f"unsupported contract token {token!r}; "
        "expected YYYYMM, YYYYMMW#, YYYYMMF#, YYYYMMW or YYYYMMF"
    )


def _parse_ym(contract_month: str) -> tuple[int, int]:
    digits = "".join(ch for ch in str(contract_month) if ch.isdigit())
    if len(digits) < 6:
        raise ValueError(f"contract_month must be YYYYMM, got {contract_month!r}")
    return int(digits[:4]), int(digits[4:6])


def resolve_contract_month(trade_date: date) -> str:
    """到期日嚴格晚於 ``trade_date`` 的最近月選（YYYYMM）；當日到期者向後滾。"""
    year, month = trade_date.year, trade_date.month
    for _ in range(13):
        if third_wednesday(year, month) > trade_date:
            return f"{year:04d}{month:02d}"
        month += 1
        if month > 12:
            month = 1
            year += 1
    raise ValueError(f"cannot resolve a contract month after {trade_date}")


def _positive_float(value: Any) -> float | None:
    """Numeric → 正 float；None／非法／非正 → None（供降級鏈使用，不擲例外）。"""
    if value is None or isinstance(value, bool):
        return None
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) and f > 0 else None


def _resolve_finmind_token() -> str | None:
    raw = os.environ.get("FINMIND_API_TOKEN", "").strip()
    return raw or None


async def fetch_txo_settlements(
    trade_date: date,
    contract_month: str,
    *,
    token: str | None = None,
    http_settings: HttpSettings | None = None,
    transport: Any = None,
) -> list[dict]:
    """抓 FinMind TXO 結算價（``contract_month`` token／``trade_date``）→ iv_surface 列。

    ``contract_month`` 接受月選（``YYYYMM``）、週選（``YYYYMMW#``／``YYYYMMF#``）或群組
    token（``YYYYMMW``／``YYYYMMF``＝該月全部週選）；每列到期日由該列自身的
    ``contract_date`` token 推導（見 :func:`expiry_from_contract_token`）。每列輸出
    strike／option_type／expiry／market_price／open_interest／option_id；僅保留有正市場價
    （結算價優先、收盤價備援）且 call／put 合法的列。非法 token 擲 ``ValueError``；
    FinMind token 缺席或回非 200 時擲 ``RuntimeError``。
    """
    match = _token_matcher(contract_month)  # 先驗證 token 形状（ValueError）
    tok = token if token is not None else _resolve_finmind_token()
    if not tok:
        raise RuntimeError("FINMIND_API_TOKEN is not set; cannot fetch live option settlements")
    settings = http_settings or get_platform_settings().http
    ds = trade_date.isoformat()
    params = {"dataset": _DATASET, "data_id": _DATA_ID, "start_date": ds, "end_date": ds}
    headers = {"Authorization": f"Bearer {tok}"}
    timeout = settings.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
    async with create_client(settings, transport=transport) as client:
        response = await asyncio.wait_for(
            request_resilient(
                _BREAKER_NAME,
                client,
                "GET",
                f"{_FINMIND_BASE_URL}/api/v4/data",
                settings=settings,
                params=params,
                headers=headers,
            ),
            timeout,
        )
    payload = response.json()
    if not isinstance(payload, dict) or payload.get("status") != 200:
        status = payload.get("status") if isinstance(payload, dict) else "?"
        msg = payload.get("msg") if isinstance(payload, dict) else payload
        raise RuntimeError(f"FinMind TXO fetch failed: status={status} msg={msg}")
    rows = payload.get("data") or []
    out: list[dict] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        cd = str(row.get("contract_date", "")).strip().upper()
        if not match(cd):
            continue
        try:
            expiry = expiry_from_contract_token(cd)
        except ValueError as exc:
            logger.warning("skipping TXO row with unparseable contract_date %r: %s", cd, exc)
            continue
        option_type = str(row.get("call_put", "")).strip().lower()
        if option_type not in ("call", "put"):
            continue
        price = _positive_float(row.get("settlement_price"))
        if price is None:
            price = _positive_float(row.get("close"))
        if price is None:
            continue
        strike = _positive_float(row.get("strike_price"))
        if strike is None:
            continue
        oi = row.get("open_interest")
        out.append(
            {
                "strike": strike,
                "option_type": option_type,
                "expiry": expiry,
                "market_price": price,
                "open_interest": int(oi) if isinstance(oi, int) and oi > 0 else 0,
                "option_id": row.get("option_id"),
            }
        )
    return out


def fetch_futures_settlement(
    client: TWSEAPIClient | None,
    trade_date: date,
    contract_month: str,
) -> float | None:
    """TAIFEX TX 期貨結算價（``contract_month``、一般時段）；不可得回 None。

    ``client`` 為 None、TAIFEX 失敗或無對應月份列時回 None（呼叫端降級 parity）。
    """
    if client is None:
        return None
    try:
        from bawan.sources.taifex.daily_report import futures_quotes

        quotes = futures_quotes(client, "TX", trade_date, trade_date)
    except Exception as exc:  # noqa: BLE001 — TAIFEX 不可得時降級 parity，不中斷曲面
        logger.warning("TAIFEX futures_quotes failed (%s); falling back to parity F", exc)
        return None
    if not quotes:
        return None
    for quote in quotes:
        if getattr(quote, "month", None) != contract_month:
            continue
        if getattr(quote, "session", None) != "一般":
            continue
        price = _positive_float(getattr(quote, "settlement", None))
        if price is None:
            price = _positive_float(getattr(quote, "close", None))
        if price is not None:
            return price
    return None


def parity_fallback_f(
    rows: list[dict],
    rate: float,
    expiry: Any = None,
    as_of: Any = None,
) -> float | None:
    """Put-call parity 中位數 F ＝ median(K + (C-P)·e^{-rT})（同履約價 call/put 對）。

    TXO 為歐洲式期货选择权，parity 成立。列自帶 ``expiry`` 時依 (strike, expiry) 分組、
    各組以自己的 T 折現（多到期日曲面）；列無 expiry 時備援用 ``expiry`` 參數。
    可用對少於一組時回 None。
    """
    from bawan.derivatives.options.pricer import time_to_expiry_years

    as_of_d = as_of if as_of is not None else date.today()
    groups: dict[tuple[float, str], dict[str, Any]] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        strike = _positive_float(row.get("strike"))
        price = _positive_float(row.get("market_price"))
        if price is None:
            price = _positive_float(row.get("settlement_price"))
        if price is None:
            price = _positive_float(row.get("close"))
        option_type = str(row.get("option_type", "")).strip().lower()
        row_expiry = row.get("expiry") or expiry
        if strike is None or price is None or option_type not in ("call", "put"):
            continue
        if row_expiry is None:
            continue
        key = (strike, str(row_expiry))
        if key not in groups:
            groups[key] = {"strike": strike, "expiry": row_expiry}
        groups[key][option_type] = price
    implied: list[float] = []
    for group in groups.values():
        call_price = group.get("call")
        put_price = group.get("put")
        if call_price is None or put_price is None:
            continue
        try:
            t_years = time_to_expiry_years(group["expiry"], as_of_d)
        except (ValueError, TypeError):
            continue
        if t_years <= 0:
            continue
        discount = math.exp(-rate * t_years)
        if discount <= 0:
            continue
        implied.append(group["strike"] + (call_price - put_price) / discount)
    return statistics.median(implied) if implied else None


async def build_live_surface(
    service: Any,
    client: TWSEAPIClient | None,
    trade_date: date,
    *,
    contract_month: str | None = None,
    rate: float | None = None,
    futures_price: float | None = None,
    token: str | None = None,
    http_settings: HttpSettings | None = None,
    transport: Any = None,
) -> dict:
    """抓 live TXO 結算價＋解標的價 F，計算 IV 曲面（委派 ``OptionsService``）。

    ``contract_month`` 接受月選（``YYYYMM``）、週選（``YYYYMMW#``＝第 # 個週三、
    ``YYYYMMF#``＝第 # 個週五）或群組 token（``YYYYMMW``／``YYYYMMF``＝該月全部週選）；
    曲面逐列帶自身到期日。TAIFEX 標的價以 token 的 YYYYMM 前綴查詢（期貨為月選契約）。
    F 解析順序：显式 ``futures_price`` → TAIFEX 結算價 → put-call parity 中位數。回傳
    ``OptionsService.iv_surface`` 的結果再加 ``provenance`` 塊（資料源、contract、到期日
    ``expiry``／``expiries``、F 及其來源）。FinMind 無列或 F 不可解時擲 ``RuntimeError``。
    """
    from bawan.derivatives.options.service import DEFAULT_RATE

    r = DEFAULT_RATE if rate is None else rate
    cm = str(contract_month or resolve_contract_month(trade_date)).strip().upper()
    _token_matcher(cm)  # 提前驗證 token 形状（ValueError）

    rows = await fetch_txo_settlements(
        trade_date,
        cm,
        token=token,
        http_settings=http_settings,
        transport=transport,
    )
    if not rows:
        raise RuntimeError(f"no FinMind TXO settlements for {cm} on {trade_date.isoformat()}")

    f_value = _positive_float(futures_price)
    f_source = "explicit" if f_value is not None else "unresolved"
    if f_value is None:
        # TAIFEX 期貨為月選契約；週選借用同月月選（token 的 YYYYMM 前綴）。
        f_value = fetch_futures_settlement(client, trade_date, cm[:6])
        f_source = "taifex" if f_value is not None else "unresolved"
    if f_value is None:
        # 列自帶逐列到期日 → parity 依 (strike, expiry) 分組折現。
        f_value = parity_fallback_f(rows, r, as_of=trade_date)
        f_source = "parity" if f_value is not None else "unresolved"
    if f_value is None:
        raise RuntimeError(
            f"cannot resolve futures price F for {cm} "
            f"(TAIFEX unavailable and put-call parity infeasible)"
        )

    surface = service.iv_surface(rows=rows, futures_price=f_value, rate=r, as_of=trade_date)
    distinct_expiries = sorted({row["expiry"] for row in rows})
    surface["provenance"] = {
        "source": "finmind:TaiwanOptionDaily",
        "data_id": _DATA_ID,
        "contract_month": cm,
        # 单一到期日（月選／單一系列週選）→ ISO 字串；多系列（群組 token）→ null，見 expiries。
        "expiry": (distinct_expiries[0].isoformat() if len(distinct_expiries) == 1 else None),
        "expiries": [d.isoformat() for d in distinct_expiries],
        "trade_date": trade_date.isoformat(),
        "rate": r,
        "futures_price": f_value,
        "futures_price_source": f_source,
        "raw_rows": len(rows),
    }
    return surface
