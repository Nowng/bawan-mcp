"""P3 gate: replay every source fixture through its parser (design.sync.full-refresh,
req.sync.local-cache). Offline — fixtures come from spike/raw captures."""

from __future__ import annotations

from pathlib import Path

from bawan.macro.normalize import parse_number
from bawan.macro.parsers.bot import parse_bot
from bawan.macro.parsers.cbc import parse_cbc
from bawan.macro.parsers.customs import parse_customs
from bawan.macro.parsers.mol import parse_mol
from bawan.macro.parsers.ndc import parse_ndc
from bawan.macro.parsers.securities import parse_securities
from bawan.macro.parsers.stocks import parse_stocks

FIX = Path(__file__).parent / "fixtures"


def _text(name: str) -> str:
    return (FIX / name).read_text(encoding="utf-8")


def _by_code(series_list):
    return {s.code: s for s in series_list}


# ------------------------------------------------------------------ MOL ----

def test_mol_replay():
    s = _by_code(parse_mol(_text("mol_monthly_json")))
    assert len(s) == 19, "MOL: one series per column (20 keys minus date)"
    gdp = s["經濟成長率"]
    unemp = s["失業率（百分比）"]
    assert unemp.unit == "百分比"
    assert gdp.frequency == "M"
    assert gdp.obs[0][0] == "2025-05-01"
    # first record had "…" for GDP growth → missing
    assert gdp.obs[0][2] is None
    assert parse_number(unemp.obs[0][2]) == 3.30
    # every series covers the same dates
    assert all(x.obs[0][0] == gdp.obs[0][0] for x in s.values())


# ------------------------------------------------------------------ BoT ----

def test_bot_replay():
    euro = _by_code(parse_bot(_text("bot_euro_json"), "euro"))
    us = _by_code(parse_bot(_text("bot_us_json"), "us"))
    assert euro and us
    assert all(c.startswith("euro:") for c in euro)
    gdp = us["us:實質GDP年成長率(%)"]
    assert gdp.obs[0][0] == "2022-01-01"  # bare year → annual
    assert gdp.frequency == "A"
    # lenient: rate target range kept as raw text
    rate = next(s for s in us.values() if "利率" in s.name)
    ranges = [raw for _, _, raw in rate.obs if raw and "-" in raw.replace(",", "")]
    assert ranges, "expected at least one range string kept raw"


# -------------------------------------------------------------- Customs ----

def test_customs_replay():
    s = _by_code(parse_customs(_text("customs_json")))
    assert len(s) == 7  # 7 value columns (年度/月份/備註 skipped)
    assert "備註" not in s
    exp = s["出口總值(新臺幣千元)"]
    assert exp.obs[0][0] == "2026-10-01"  # ROC 115/10
    assert parse_number(exp.obs[0][2]) == 3090379698.0


# ------------------------------------------------------------------ NDC ----

def test_ndc_replay():
    s = _by_code(parse_ndc((FIX / "ndc_cycle_zip").read_bytes()))
    main = s["景氣指標與燈號:領先指標綜合指數"]
    assert main.obs[0][0] == "1982-01-01"
    assert parse_number(main.obs[0][2]) is not None
    _score = s["景氣指標與燈號:景氣對策信號綜合分數"]
    signal = s["景氣指標與燈號:景氣對策信號"]
    assert signal.obs[-1][2] in ("紅", "黃藍", "藍", "黃綠", "綠")  # lenient text
    # schema-*/manifest skipped; all 5 data tables present
    stems = {c.split(":")[0] for c in s}
    assert stems == {
        "景氣指標與燈號", "景氣對策信號構成項目", "領先指標構成項目",
        "同時指標構成項目", "落後指標構成項目",
    }
    # 1982..2026 → ~538 rows per series
    assert len(main.obs) >= 500


# --------------------------------------------------------------- Stocks ----

def test_stocks_replay():
    listed = _by_code(parse_stocks(_text("listed_stock_json"), "listed"))
    otc = _by_code(parse_stocks(_text("otc_stock_json"), "otc"))
    assert listed and otc
    turnover = listed["listed:周轉率"]
    assert turnover.obs[0][0] == "2026-03-01"  # 年月 202603
    assert "公告日期" not in " ".join(listed)  # skipped key
    assert len(turnover.obs) == 3  # rolling window


# ------------------------------------------------- P2 regressions (cbc) ----

def test_cbc_fixtures_still_parse():
    for name, code in [("cbc_BP01D01", "BP01D01"), ("cbc_EF03M01", "EF03M01"),
                       ("cbc_EG65Y01", "EG65Y01"), ("cbc_FL01_cn", "FL01_cn")]:
        s = parse_cbc(_text(name))
        assert s.code == code
        assert s.obs


def test_securities_fixture_replay():
    s = _by_code(parse_securities(_text("cbc_securities_csv")))
    assert len(s) == 8  # 年月 + 8 value columns
    bal = s["COL00"]
    assert bal.name == "證券劃撥存款月底餘額億元"
    assert bal.obs[0][0] == "1991-01-01"  # ROC 80/01
    assert bal.obs[-1][0] == "2026-10-01"
    assert len(bal.obs) == 430
