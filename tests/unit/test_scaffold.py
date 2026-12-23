import pytest


def test_bawan_platform_is_importable():
    import bawan  # noqa: F401
    import bawan.platform  # noqa: F401


def test_offline_harness_blocks_live_network():
    import requests
    with pytest.raises(AssertionError, match="blocked live network"):
        requests.get("https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY")
