from urllib.parse import urlparse

import pytest
import requests

_ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1"}


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "offline: unit/contract test that must not hit a live API"
    )


@pytest.fixture(autouse=True)
def block_network(monkeypatch, request):
    if request.node.get_closest_marker("integration"):
        yield                      # live test: do NOT patch — upstream access allowed
        return
    original = requests.Session.request

    def guarded(self, method, url, *args, **kwargs):
        host = urlparse(url).hostname or ""
        if host not in _ALLOWED_HOSTS:
            raise AssertionError(f"blocked live network call to {url} in offline tests")
        return original(self, method, url, *args, **kwargs)

    monkeypatch.setattr(requests.Session, "request", guarded)
    yield
