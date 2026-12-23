import pytest
from requests.adapters import HTTPAdapter
from urllib3.exceptions import MaxRetryError

from bawan.platform.http_transport import (
    NON_STRICT_X509_SITES,
    UpstreamRetry,
    _NonStrictX509Adapter,
    new_site_session,
    upstream_retry,
)


class _Resp:
    """Minimal fake: UpstreamRetry.increment reads only .headers."""

    def __init__(self, headers):
        self.headers = headers


def test_upstream_retry_caps_large_retry_after():
    r = upstream_retry()
    resp = _Resp({"Retry-After": "9999"})
    with pytest.raises(MaxRetryError):
        # Retry-After far beyond MAX_RETRY_AFTER (10.0) must not be honored.
        r.increment(method="GET", url="https://x/", response=resp, _pool=None, _stacktrace=None)


def test_upstream_retry_get_backoff_time_respects_min():
    r = upstream_retry()
    # MIN_BACKOFF = 1.0 floor even when super() would return less.
    assert r.get_backoff_time() >= 1.0


def test_new_site_session_mounts_retry_adapter():
    s = new_site_session("twse")
    adapter = s.adapters["https://"]
    assert isinstance(adapter, HTTPAdapter)
    assert isinstance(adapter.max_retries, UpstreamRetry)


def test_cbc_verify_true_mounts_non_strict_adapter():
    cbc = new_site_session("cbc.gov.tw", verify=True)
    assert isinstance(cbc.adapters["https://"], _NonStrictX509Adapter)


def test_cbc_verify_false_uses_plain_adapter():
    cbc = new_site_session("cbc.gov.tw", verify=False)
    assert not isinstance(cbc.adapters["https://"], _NonStrictX509Adapter)


def test_non_strict_site_set_contains_cbc():
    assert "cbc.gov.tw" in NON_STRICT_X509_SITES
