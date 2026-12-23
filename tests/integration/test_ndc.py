# follow-up B (integration gate) — NDC (國發會) live drift tests, ported from
# TWSEMCPServer/tests/contract/test_tdcc_macro_api.py::TestNdcBusinessCycle (impl-map §6).
"""國發會兩個檔只透過 bawan/sources/ndc/indicators.py 讀：zip 內依檔名找 CSV，每張表首欄是 Date
（YYYYMM）；下載內容不是 zip（連結失效）、找不到檔案或表頭改了，gateway 丟 UpstreamFormatError。"""
import pytest

from bawan.sources.ndc.indicators import CYCLE_TABLES, business_cycle, pmi
from tests.integration.helpers import gateway_or_skip

pytestmark = pytest.mark.integration


class TestNdcBusinessCycle:
    @pytest.mark.parametrize("table", list(CYCLE_TABLES))
    def test_every_zip_table_parses(self, table):
        data = gateway_or_skip(business_cycle, table)
        assert data is not None and data.rows, f"{CYCLE_TABLES[table]} 沒有資料列"

    def test_signal_table_keeps_its_columns(self):
        data = gateway_or_skip(business_cycle, "signal")
        assert {"景氣對策信號綜合分數", "景氣對策信號"} <= set(data.columns), f"燈號欄位已變更: {data.columns}"

    def test_pmi_csv(self):
        data = gateway_or_skip(pmi)
        assert data is not None and data.columns == ("PMI", "NMI"), "PMI CSV 表頭已變更（或連結失效）"
