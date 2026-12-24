"""Yahoo Finance 法人預估共識 (analyst consensus) — 第三方聚合預估，非交易所官方資料。

``GET https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}?modules=financialData,earningsTrend,recommendationTrend&crumb={crumb}``

Reply shape (sanitized real captures 2026-12-24, ``tests/fixtures/yahoo_analyst/``)::

    {"quoteSummary": {"result": [{
        "financialData": {
            "targetMeanPrice": {"raw": 3422.7144, "fmt": "3,422.71"}, ... same for
            "targetMedianPrice" / "targetHighPrice" / "targetLowPrice" / "currentPrice",
            "recommendationMean": {"raw": 1.30556, ...}, "recommendationKey": "strong_buy",
            "numberOfAnalystOpinions": {"raw": 35, ...}, "financialCurrency": "TWD"},
        "earningsTrend": {"trend": [
            {"period": "0q", "earningsEstimate": {"avg": {"raw": 33.14312, ...},
             "low": ..., "high": ..., "numberOfAnalysts": {"raw": 21, ...}}, ...},
            ... "+1q" / "0y" / "+1y" ...]},
        "recommendationTrend": {"trend": [
            {"period": "0m", "strongBuy": 9, "buy": 26, "hold": 1, "sell": 0, "strongSell": 0}]}}]}}

Symbol rules (live probes 2026-12-24, design doc D3): listed stocks are ``{code}.TW``, OTC ``{code}.TWO``.
A symbol Yahoo does not cover answers HTTP 404 with body ``{"quoteSummary": {"error": {"code": "Not Found"}}}``.
Letters are part of a symbol (``00713B`` is a different stock from ``00713``) — never strip them.

quoteSummary needs a cookie+crumb handshake: ``GET https://fc.yahoo.com/`` plants the cookie (may answer
non-200; the cookie still lands in the jar), then ``GET https://query1.finance.yahoo.com/v1/test/getcrumb``
returns the crumb text. A stale crumb or an HTML block page is retried once after re-handshaking.

Consensus changes at most daily → 86400s cache; the handshake (cookie jar + crumb) is reused per process.
"""

import json
import threading
from dataclasses import dataclass
from decimal import Decimal

import requests

from ...platform.api_client import TWSEAPIClient
from ...platform.errors import InvalidArgument, UpstreamFormatError
from ...platform.parse import decimal_or_none, int_or_none

QUOTE_SUMMARY_URL = "https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}"
MODULES = "financialData,earningsTrend,recommendationTrend"
COOKIE_URL = "https://fc.yahoo.com/"
CRUMB_URL = "https://query1.finance.yahoo.com/v1/test/getcrumb"
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
CACHE_TTL = 86400  # consensus refreshes at most daily
EPS_PERIODS = ("0q", "+1q", "0y", "+1y")
_NOT_FOUND = "not_found"


@dataclass(frozen=True)
class EpsEstimate:
    """One period's EPS consensus (period: 0q / +1q / 0y / +1y)."""

    period: str
    avg: Decimal | None
    low: Decimal | None
    high: Decimal | None
    number_of_analysts: int | None


@dataclass(frozen=True)
class RatingDistribution:
    """This month's (period "0m") analyst rating distribution."""

    strong_buy: int
    buy: int
    hold: int
    sell: int
    strong_sell: int


@dataclass(frozen=True)
class AnalystConsensus:
    """Analyst consensus for one stock — Yahoo's third-party aggregation, not exchange data."""

    symbol: str  # the Yahoo symbol actually answered (.TW or .TWO)
    currency: str | None  # financialData.financialCurrency, e.g. "TWD"
    analyst_count: int | None  # numberOfAnalystOpinions
    recommendation_key: str | None  # strong_buy / buy / hold / sell / strong_sell
    recommendation_mean: Decimal | None  # 1 = strongest buy … 5 = strongest sell
    target_mean: Decimal | None
    target_median: Decimal | None
    target_high: Decimal | None
    target_low: Decimal | None
    current_price: Decimal | None
    distribution: RatingDistribution | None
    eps_estimates: tuple[EpsEstimate, ...]  # 0q, +1q, 0y, +1y in that order


def _raw(node):
    """Yahoo ``{raw, fmt}`` node → the raw scalar; a bare scalar passes through; missing → None."""
    if isinstance(node, dict):
        node = node.get("raw")
    if node is None or node == "":
        return None
    return node


def _dec(node) -> Decimal | None:
    return decimal_or_none(_raw(node))


def _count(node) -> int | None:
    return int_or_none(_raw(node))


def _str(node) -> str | None:
    return node if isinstance(node, str) and node else None


def resolve_symbol(symbol: str) -> tuple[str, ...]:
    """Yahoo symbol candidates: listed ``.TW`` first, then OTC ``.TWO``.

    A symbol already carrying a ``.TW``/``.TWO`` suffix is echoed as-is. Letters belong to the
    symbol itself (``00713B`` ≠ ``00713``) and are never stripped.
    """
    code = symbol.strip().upper()
    if code.endswith(".TW") or code.endswith(".TWO"):
        return (code,)
    return (f"{code}.TW", f"{code}.TWO")


def parse_consensus(payload: dict, symbol: str) -> AnalystConsensus:
    """A quoteSummary v10 reply → ``AnalystConsensus`` (shape in the module docstring)."""
    summary = payload.get("quoteSummary") if isinstance(payload, dict) else None
    results = (summary or {}).get("result") or []
    first = results[0] if results and isinstance(results[0], dict) else {}

    def section(name: str) -> dict:
        node = first.get(name)
        return node if isinstance(node, dict) else {}

    fd = section("financialData")
    et = section("earningsTrend")
    rt = section("recommendationTrend")

    eps_rows = [row for row in (et.get("trend") or []) if isinstance(row, dict)]
    by_period = {row.get("period"): row for row in eps_rows}
    eps_estimates = []
    for period in EPS_PERIODS:
        est = by_period.get(period, {}).get("earningsEstimate")
        est = est if isinstance(est, dict) else {}
        eps_estimates.append(
            EpsEstimate(
                period=period,
                avg=_dec(est.get("avg")),
                low=_dec(est.get("low")),
                high=_dec(est.get("high")),
                number_of_analysts=_count(est.get("numberOfAnalysts")),
            )
        )

    dist_rows = [row for row in (rt.get("trend") or []) if isinstance(row, dict)]
    dist_row = next((row for row in dist_rows if row.get("period") == "0m"), {})

    def count(key: str) -> int:
        return _count(dist_row.get(key)) or 0

    return AnalystConsensus(
        symbol=symbol,
        currency=_str(fd.get("financialCurrency")),
        analyst_count=_count(fd.get("numberOfAnalystOpinions")),
        recommendation_key=_str(fd.get("recommendationKey")),
        recommendation_mean=_dec(fd.get("recommendationMean")),
        target_mean=_dec(fd.get("targetMeanPrice")),
        target_median=_dec(fd.get("targetMedianPrice")),
        target_high=_dec(fd.get("targetHighPrice")),
        target_low=_dec(fd.get("targetLowPrice")),
        current_price=_dec(fd.get("currentPrice")),
        distribution=RatingDistribution(
            strong_buy=count("strongBuy"),
            buy=count("buy"),
            hold=count("hold"),
            sell=count("sell"),
            strong_sell=count("strongSell"),
        ),
        eps_estimates=tuple(eps_estimates),
    )


def _error_code(payload) -> str | None:
    """``quoteSummary.error.code`` when Yahoo answered with an error envelope, else None."""
    summary = payload.get("quoteSummary") if isinstance(payload, dict) else None
    error = (summary or {}).get("error") if isinstance(summary, dict) else None
    if isinstance(error, dict):
        return _str(error.get("code"))
    return None


class YahooAnalystClient:
    """Reads analyst consensus from Yahoo's quoteSummary v10 endpoint.

    ``get_consensus(symbol)`` returns ``None`` when Yahoo has no coverage for the symbol
    (every ``.TW``/``.TWO`` candidate answers 404) — a coverage fact, not a failure.
    """

    def __init__(self, api_client: TWSEAPIClient | None = None) -> None:
        self._api = api_client if api_client is not None else TWSEAPIClient.get_instance()
        self._session = requests.Session()  # stateful: carries the handshake cookie jar
        self._lock = threading.Lock()
        self._crumb: str | None = None
        self._resolved: dict[str, str] = {}  # bare code → candidate that answered

    # -- handshake -----------------------------------------------------------

    def _invalidate_handshake(self) -> None:
        with self._lock:
            self._crumb = None
            self._session.cookies.clear()

    def _ensure_handshake(self) -> str:
        """Plant the fc.yahoo.com cookie and fetch the crumb; both reused per process."""
        with self._lock:
            if self._crumb is not None:
                return self._crumb
            # fc.yahoo.com may answer non-200 while still setting the cookie — ignore status.
            try:
                self._api.fetch_bytes(COOKIE_URL, session=self._session, cache_ttl=0)
            except requests.RequestException:
                pass
            body = self._api.fetch_bytes(CRUMB_URL, session=self._session, cache_ttl=0)
            crumb = body.decode("utf-8", errors="replace").strip()
            if not crumb or crumb.startswith("<"):
                self._crumb = None
                raise UpstreamFormatError(f"Yahoo crumb 握手失敗：{crumb[:80]!r}")
            self._crumb = crumb
            return crumb

    def _cookie_header(self) -> dict[str, str]:
        jar = self._session.cookies.get_dict()
        headers = {"User-Agent": USER_AGENT}
        if jar:
            headers["Cookie"] = "; ".join(f"{name}={value}" for name, value in jar.items())
        return headers

    # -- fetch -----------------------------------------------------------------

    def _fetch_candidate(self, symbol: str):
        """One candidate symbol: ``AnalystConsensus``, ``_NOT_FOUND``, or raises."""
        for attempt in (1, 2):
            crumb = self._ensure_handshake()
            url = f"{QUOTE_SUMMARY_URL.format(symbol=symbol)}?modules={MODULES}&crumb={crumb}"
            try:
                body = self._api.fetch_bytes(
                    url, headers=self._cookie_header(), cache_ttl=CACHE_TTL
                )
            except requests.HTTPError as e:
                response = e.response
                if response is not None and response.status_code == 404:
                    return _NOT_FOUND  # Yahoo has no coverage — a normal answer, not a failure
                raise
            try:
                payload = json.loads(body.decode("utf-8", errors="replace"))
            except json.JSONDecodeError:
                if attempt == 1:
                    self._invalidate_handshake()  # stale crumb or a block page — retry once
                    continue
                raise UpstreamFormatError(f"Yahoo quoteSummary 非 JSON 回應：{symbol}") from None
            error = _error_code(payload)
            if error == "Not Found":
                return _NOT_FOUND
            if error is not None or not (payload.get("quoteSummary") or {}).get("result"):
                if attempt == 1:
                    self._invalidate_handshake()  # crumb expiry et al. — retry once
                    continue
                raise UpstreamFormatError(
                    f"Yahoo quoteSummary 讀取失敗：{error or '缺少 result'}（{symbol}）"
                )
            return parse_consensus(payload, symbol)
        raise UpstreamFormatError(f"Yahoo quoteSummary 讀取失敗：{symbol}")  # unreachable

    def get_consensus(self, symbol: str) -> AnalystConsensus | None:
        """Consensus for ``symbol``; ``None`` when Yahoo covers neither ``.TW`` nor ``.TWO``."""
        bare = symbol.strip().upper()
        if not bare:
            raise InvalidArgument("symbol 不可為空")
        candidates = (self._resolved[bare],) if bare in self._resolved else resolve_symbol(bare)
        for candidate in candidates:
            outcome = self._fetch_candidate(candidate)
            if outcome == _NOT_FOUND:
                continue
            self._resolved[bare] = candidate  # remember which listing answered
            return outcome
        return None
