import json
from pathlib import Path

import pytest

from bawan.macro.parsers.cbc import infer_frequency, parse_cbc
from bawan.macro.parsers.common import ParseError
from bawan.macro.parsers.securities import parse_securities

FIX = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize("fixture", ["cbc_EF03M01", "cbc_BP01D01", "cbc_EG65Y01", "cbc_FL01_cn"])
def test_cbc_fixtures_parse(fixture):
    s = parse_cbc((FIX / fixture).read_text(encoding="utf-8"))
    assert s.code and s.name
    assert s.obs, "fixture should yield observations"


def test_cbc_ef03m01_structure():
    s = parse_cbc((FIX / "cbc_EF03M01").read_text(encoding="utf-8"))
    assert s.code == "EF03M01"
    assert s.frequency == "M"
    # Table1(8) x Table2(2) = 16 value cols -> 474 rows x 16 obs per row
    assert len(s.obs) == 474 * 16
    first_date, first_dims, first_raw = s.obs[0]
    assert first_date == "1987-05-01"
    assert first_dims[0].startswith("貨幣機構存款")
    assert float(first_raw.replace(",", "")) == 34904.0


def test_cbc_bp01d01_daily_western():
    s = parse_cbc((FIX / "cbc_BP01D01").read_text(encoding="utf-8"))
    assert s.frequency == "D"
    assert s.obs[0][0] == "1993-01-05"  # 19930105 treated as western


def test_cbc_fl01_four_tables():
    s = parse_cbc((FIX / "cbc_FL01_cn").read_text(encoding="utf-8"))
    assert len(s.dims) == 4
    assert s.obs[0][0] == "2001-01-01"  # " 2001" stripped, bare year


def test_cbc_cartesian_mismatch_raises():
    doc = json.loads((FIX / "cbc_EF03M01").read_text(encoding="utf-8"))
    doc["data"]["dataSets"][0] = doc["data"]["dataSets"][0][:-1]  # truncate a row
    with pytest.raises(ParseError, match="expected"):
        parse_cbc(json.dumps(doc, ensure_ascii=False))


@pytest.mark.parametrize("code,freq", [("EF03M01", "M"), ("BP01D01", "D"), ("EG65Y01", "Y"), ("X01Q02", "Q")])
def test_infer_frequency(code, freq):
    assert infer_frequency(code) == freq


def test_securities_recompose():
    series = parse_securities((FIX / "cbc_securities_csv").read_text(encoding="utf-8"))
    assert len(series) == 8  # 8 named value columns
    s0 = series[0]
    assert "月底餘額" in s0.name
    # first row 80/01 = 1991-01, value "1,837" recomposed from split fields
    first = s0.obs[0]
    assert first[0] == "1991-01-01"
    assert float(first[2].replace(",", "")) == 1837.0


def test_securities_all_rows_aligned():
    series = parse_securities((FIX / "cbc_securities_csv").read_text(encoding="utf-8"))
    n = len(series[0].obs)
    assert n == len(series[-1].obs)
    for s in series:
        dates = [o[0] for o in s.obs]
        assert dates == sorted(dates), f"{s.code} out of order"
        assert all(v == "" or v.replace(",", "").replace("-", "").replace(".", "").isdigit()
                   for _, _, v in s.obs)
