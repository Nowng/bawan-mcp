"""財報健檢（get_company_health_check）：MOPS 資料組裝＋工具壳（P2 Task 2）。

計算版與 ``company_fundamental_healthcheck_prompt`` 五維度同源（獲利能力/成長性/
財務結構/配息政策/公司治理，權重 30/20/20/15/15）；無憑空數字——每個準則的值都
直接來自 MOPS 公開報表（t164sb03/04/05、t05st09_2、stapap1），拿不到→
insufficient_data，並在 ``data_notes`` 說明。近四季/前四季以最近 8 個已公告季度
的綜合損益表累計算。
"""

from __future__ import annotations

import datetime as dt
import re

from fastmcp import FastMCP

from ...platform.api_client import TWSEAPIClient
from ...sources.mops.client import leaf_titles, mops_post
from ...sources.mops.financial_statements import FinancialStatement, financial_statement
from ...sources.mops.insiders import board_holdings
from ..services.fundamentals_numeric import to_float
from ..services.health_check import score_company_health

ROC_EPOCH = 1911

# (行項關鍵字, 依序嘗試)：第一組先找到先用
_REVENUE = ("營業收入淨額", "營業收入")
_GROSS = ("營業毛利（毛損）", "營業毛利", "營業毛損")
_PROFIT = ("本期稅後淨利", "本期淨利（淨損）", "本期淨利", "本期淨損")
_PRETAX = ("本期稅前淨利", "本期稅前淨損")
_EPS = ("基本每股盈餘",)
_INTEREST = ("利息費用",)
_ASSETS = ("資產總計",)
_LIABILITIES = ("負債總計",)
_CURRENT_ASSETS = ("流動資產合計",)
_CURRENT_LIABILITIES = ("流動負債合計",)
_OCF = ("營業活動之淨現金流入（流出）", "營業活動之淨現金流入", "營業活動之淨現金流出")

_QUARTER_COL = re.compile(r"^(\d+)年第(\d)季\s*金額")
_CASH_DIV_COLS = (
    "盈餘分配之現金股利（元/股）",
    "法定盈餘公積發放之現金（元/股）",
    "資本公積發放之現金（元/股）",
)


def _amount(statement: FinancialStatement, keywords: tuple[str, ...],
            col_predicate=None) -> float | None:
    """第一條含关键字行項的第一個金額欄值→float；找不到→None。"""
    if statement is None:
        return None
    for kw in keywords:
        line = next((ln for ln in statement.lines if kw in ln.item), None)
        if line is None:
            continue
        for i, col in enumerate(statement.columns):
            if i >= len(line.values):
                break
            if col_predicate is not None and not col_predicate(col):
                continue
            value = to_float(line.values[i])
            if value is not None:
                return value
    return None


def _is_amount_col(col: str) -> bool:
    return col.endswith("金額")


def _quarter_amounts(statement: FinancialStatement | None):
    """指定季度的損益表：取當季「金額」欄（第一個非 % 金額欄）。"""
    return _amount(statement, _REVENUE, _is_amount_col), _amount(statement, _GROSS, _is_amount_col), \
        _amount(statement, _PROFIT, _is_amount_col)


def _completed_quarters(today: dt.date, limit: int = 8, max_tries: int = 16) -> list[tuple[int, int]]:
    """自最近一季往前推的（民國年, 季）清單；只回已結束的季度。"""
    year, month = today.year - ROC_EPOCH, today.month
    season = (month - 1) // 3 + 1  # 本季尚未結束；最近一筆完整季＝上季
    y, s = year - (1 if season == 1 else 0), (season - 1) or 4
    quarters: list[tuple[int, int]] = []
    for _ in range(max_tries):
        if len(quarters) >= limit:
            break
        quarters.append((y, s))
        s -= 1
        if s == 0:
            y, s = y - 1, 4
    return quarters[:limit]


def _sum_quarters(client: TWSEAPIClient, code: str, quarters: list[tuple[int, int]]) -> dict | None:
    """逐季抓綜合損益表並加總 revenue/gross/profit；任一季度缺→None。"""
    totals = {"revenue": 0.0, "gross": 0.0, "profit": 0.0}
    for roc_year, season in quarters:
        try:
            statement = financial_statement(client, "income", code, roc_year, season)
        except Exception:  # noqa: BLE001 - 單季缺料不拖垮整體
            statement = None
        revenue, gross, profit = _quarter_amounts(statement)
        if revenue is None or gross is None or profit is None:
            return None
        totals["revenue"] += revenue
        totals["gross"] += gross
        totals["profit"] += profit
    return totals


def _dividend_cash_by_year(client: TWSEAPIClient, code: str, years: int = 6) -> dict[int, float]:
    """股利所屬年度（queryType=2）→ 現金股利合計（元/股）；缺料回空 dict。"""
    this_year = dt.date.today().year - ROC_EPOCH
    try:
        result = mops_post(client, "t05st09_2", {
            "companyId": code,
            "dataType": "2",
            "firstYear": str(this_year - years),
            "lastYear": str(this_year),
            "queryType": "2",
        })
    except Exception:  # noqa: BLE001
        return {}
    if not result:
        return {}
    section = result.get("commonStock") or {}
    titles = leaf_titles(section.get("titles", []))
    rows = section.get("data") or []
    if not titles or not rows:
        return {}
    index = {name: i for i, name in enumerate(titles)}
    year_col = index.get("股利所屬年（季）度")
    div_cols = [index[c] for c in _CASH_DIV_COLS if c in index]
    if year_col is None or not div_cols:
        return {}
    by_year: dict[int, float] = {}
    for row in rows:
        year_label = re.match(r"(\d+)", str(row[year_col]).strip())
        if not year_label:
            continue
        roc_year = int(year_label.group(1))
        total = sum(to_float(row[i]) or 0.0 for i in div_cols if i < len(row))
        if total > 0:
            by_year[roc_year] = by_year.get(roc_year, 0.0) + total
    return by_year


def _independent_director_ratio(client: TWSEAPIClient, code: str) -> float | None:
    """最近一期董監事名單：獨立董事席次／總席次；拿不到→None。"""
    try:
        holdings = board_holdings(client, code)
    except Exception:  # noqa: BLE001
        return None
    if holdings is None or not holdings.holdings:
        return None
    total = len(holdings.holdings)
    independent = sum(1 for h in holdings.holdings if "獨立董事" in h.title)
    return independent / total if total else None


def build_health_check(client: TWSEAPIClient, code: str, today: dt.date | None = None) -> dict:
    """組裝 facts→評分。``code`` 為股票代號（如 "2330"）。"""
    today = today or dt.date.today()
    code = code.strip()
    notes: list[str] = []

    latest_income = financial_statement(client, "income", code)
    if latest_income is None:
        return {"status": "error", "error": f"查無 {code} 的最近一期綜合損益表（可能尚未公告，或代號有誤）"}
    company_name = latest_income.name or code

    balance = financial_statement(client, "balance", code)
    cashflow = financial_statement(client, "cashflow", code)

    quarters = _completed_quarters(today)
    recent, older = quarters[:4], quarters[4:8]
    recent_sum = _sum_quarters(client, code, recent)
    older_sum = _sum_quarters(client, code, older) if len(older) == 4 else None
    if recent_sum is None:
        notes.append("近四季綜合損益表不完整：毛利率趨勢、營收/淨利 YoY 缺料")
    if recent_sum is not None and older_sum is None:
        notes.append("前四季綜合損益表不完整：YoY 與趨勢比較缺料")

    facts: dict[str, float | None] = {}

    def _pct(numerator: float | None, denominator: float | None) -> float | None:
        if numerator is None or denominator in (None, 0):
            return None
        return numerator / denominator * 100

    latest_revenue = _amount(latest_income, _REVENUE, _is_amount_col)
    latest_gross = _amount(latest_income, _GROSS, _is_amount_col)
    latest_profit = _amount(latest_income, _PROFIT, _is_amount_col)
    facts["gross_margin_level"] = _pct(latest_gross, latest_revenue)
    facts["net_margin_level"] = _pct(latest_profit, latest_revenue)

    if recent_sum is not None and older_sum is not None:
        facts["gross_margin_trend"] = _pct(recent_sum["gross"], recent_sum["revenue"]) - \
            _pct(older_sum["gross"], older_sum["revenue"])
        facts["revenue_yoy"] = (recent_sum["revenue"] / older_sum["revenue"] - 1) * 100 \
            if older_sum["revenue"] else None
        facts["profit_yoy"] = (recent_sum["profit"] / older_sum["profit"] - 1) * 100 \
            if older_sum["profit"] else None
    else:
        facts["gross_margin_trend"] = None
        facts["revenue_yoy"] = None
        facts["profit_yoy"] = None

    pretax = _amount(latest_income, _PRETAX, _is_amount_col)
    interest = _amount(latest_income, _INTEREST, _is_amount_col)
    facts["interest_coverage"] = ((pretax + interest) / interest) \
        if pretax is not None and interest not in (None, 0) else None

    ocf = _amount(cashflow, _OCF) if cashflow is not None else None
    facts["ocf_to_net_income"] = (ocf / latest_profit) if ocf is not None and latest_profit else None

    if balance is None:
        notes.append("查無最近一期資產負債表：財務結構缺料")
    facts["debt_ratio"] = _pct(_amount(balance, _LIABILITIES, _is_amount_col),
                               _amount(balance, _ASSETS, _is_amount_col)) if balance else None
    facts["current_ratio"] = _pct(_amount(balance, _CURRENT_ASSETS, _is_amount_col),
                                  _amount(balance, _CURRENT_LIABILITIES, _is_amount_col)) if balance else None

    by_year = _dividend_cash_by_year(client, code)
    recent5 = sorted(by_year)[-5:]
    facts["dividend_stability"] = float(len(recent5)) if by_year else None
    if not by_year:
        notes.append("查無近 6 年現金股利紀錄：配息政策缺料")
    eps_annual = None
    if recent5:
        roc_year = recent5[-1]
        try:
            annual = financial_statement(client, "income", code, roc_year, 4)
        except Exception:  # noqa: BLE001
            annual = None
        eps_annual = _amount(annual, _EPS, _is_amount_col) if annual else None
    facts["payout_ratio"] = _pct(by_year.get(recent5[-1]) if recent5 else None, eps_annual)

    facts["independent_director_ratio"] = _independent_director_ratio(client, code)
    facts["director_shareholding_change"] = None  # v1 不解析持股比率變化；固定缺料
    notes.append("董監持股比率變化尚無可靠 MOPS 欄位：該準則標 insufficient_data")

    missing = [k for k, v in facts.items() if v is None]
    notes.extend(f"缺料準則：{k}" for k in missing if k not in notes[-1])

    scored = score_company_health(facts)
    as_of = f"民國{today.year - ROC_EPOCH}年{today.month}月（最近完整四季：{'、'.join(f'{y}年第{s}季' for y, s in reversed(recent))}）"
    return {
        "status": "success",
        "symbol": code,
        "company_name": company_name,
        "as_of": as_of,
        "total_score": scored["total_score"],
        "grade": scored["grade"],
        "dimensions": scored["dimensions"],
        "data_notes": notes,
    }


def register_tools(mcp: FastMCP, client: TWSEAPIClient | None = None) -> None:
    """註冊財報健檢工具。"""
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool
    def get_company_health_check(symbol: str) -> dict:
        """公司財報健檢（公開資訊觀測站）：五維度 13 準則評分，输出總分（0–100）、A–D 等級與逐準則明細。

        維度與權重：獲利能力(30)、成長性(20)、財務結構(20)、配息政策(15)、公司治理(15)。
        每個準則附原始數值與門檻；MOPS 缺料的準則標 insufficient_data 並自權重重正規化。
        計算版與 company_fundamental_healthcheck_prompt 五維度同源；無憑空數字。

        Args:
            symbol: 股票代號，例如 "2330"
        """
        try:
            return build_health_check(_client, symbol)
        except Exception as exc:  # noqa: BLE001
            return {"status": "error", "error": str(exc)}
