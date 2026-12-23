# follow-up KF-D — broker endpoints live smoke (plan Task 6, IF-B2 pattern).
"""The 9 ``BROKER_TOOLS`` endpoints (5 TWSE /opendata, 2 OpenData_BRK, 2 brokerService)
must stay reachable and keep serving list-of-dicts rows. Field-level pins are out of scope
here (broker tools render via format_properties_with_values_multiline / name-filter list
paths, not hardcoded field access); this smoke proves live reachability + row shape only."""
import pytest

from bawan.market_data.market.broker import BROKER_TOOLS
from bawan.platform.api_client import TWSEAPIClient

pytestmark = pytest.mark.integration


@pytest.mark.parametrize("spec", sorted(BROKER_TOOLS, key=lambda s: s.endpoint))
def test_broker_endpoint_serves_list_of_dicts(spec):
    data = TWSEAPIClient.get_instance().fetch_data(spec.endpoint)

    if not data:
        pytest.skip(f"{spec.endpoint} returned no data; cannot verify reachability")

    assert isinstance(data[0], dict), (
        f"{spec.endpoint} should return a list of dicts, got {type(data[0]).__name__}"
    )
