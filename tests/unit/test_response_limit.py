from bawan.platform.response_limit import MSG_RESPONSE_TRUNCATED, response_limit


def test_response_limit_returns_middleware():
    mw = response_limit(max_size=100)
    assert mw is not None  # a ResponseLimitingMiddleware instance


def test_truncation_suffix_is_the_exact_copy():
    mw = response_limit(max_size=1000)
    assert mw.truncation_suffix == MSG_RESPONSE_TRUNCATED.format(max_size=1000)


def test_chinese_truncation_cuts_at_codepoint_boundary_no_mojibake():
    # Pins Review Focus #3: probe fastmcp's truncation directly (no full middleware
    # pipeline needed) — a Chinese payload past the cap must be cut at a UTF-8
    # codepoint boundary; the partial trailing char is dropped, never mojibake'd.
    mw = response_limit(max_size=1000)
    payload = "台積電鴻海" * 500  # multi-byte, well past the cap
    result = mw._truncate_to_result(payload)
    text = result.content[0].text
    assert text.endswith(mw.truncation_suffix)
    body = text[: -len(mw.truncation_suffix)]
    assert "\ufffd" not in body  # no replacement char
    assert payload.startswith(body)  # whole chars only — clean prefix
    body.encode("utf-8").decode("utf-8")  # round-trips as valid UTF-8
