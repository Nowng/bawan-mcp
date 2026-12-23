import requests.exceptions

from bawan.platform.errors import (
    DeadlineExceeded,
    InvalidArgument,
    UpstreamFormatError,
    UpstreamUnavailable,
)


def test_exception_hierarchy():
    assert issubclass(InvalidArgument, ValueError)
    assert issubclass(UpstreamFormatError, ValueError)
    assert issubclass(DeadlineExceeded, TimeoutError)
    assert issubclass(UpstreamUnavailable, requests.exceptions.ConnectionError)
