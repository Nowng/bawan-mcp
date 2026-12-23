# follow-up KF-D — ESG remainder endpoints live smoke (plan Task 6, IF-B2 pattern).
"""The 19 ``EXTRA_COMPANY_TOOLS`` ESG endpoints must stay reachable and keep serving
list-of-dicts rows with a 公司代號 column (TSMC 2330 present in every current period).
Field-level pins for L_15/L_17/L_20 already live in test_twse_openapi.py via
TOOL_REQUIRED_FIELDS (the three custom tools in esg.py hardcode those fields); this smoke
covers reachability + row shape for the whole family."""
import pytest

from bawan.market_data.company.esg import EXTRA_COMPANY_TOOLS
from bawan.platform.api_client import TWSEAPIClient

pytestmark = pytest.mark.integration

FIXED_STOCK = "2330"  # TSMC — files every ESG answer; absent row here would be real drift.


@pytest.mark.parametrize("spec", sorted(EXTRA_COMPANY_TOOLS, key=lambda s: s.endpoint))
def test_esg_endpoint_serves_rows_with_fixed_stock(spec):
    data = TWSEAPIClient.get_instance().fetch_data(spec.endpoint)

    if not data:
        pytest.skip(f"{spec.endpoint} returned no data; cannot verify reachability")

    assert isinstance(data[0], dict), (
        f"{spec.endpoint} should return a list of dicts, got {type(data[0]).__name__}"
    )
    row = next((r for r in data if r.get("公司代號") == FIXED_STOCK), None)
    assert row is not None, (
        f"{spec.endpoint} has no row for {FIXED_STOCK} while serving {len(data)} rows — "
        f"公司代號 column renamed or the company dropped out of the filing set?"
    )
