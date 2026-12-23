from bawan.platform.formatters import cap_rows, format_list_response


def test_format_list_response_empty_returns_no_matching():
    assert format_list_response([], "股票") == "查無符合條件的股票。"


def test_format_list_response_renders_header_and_rows():
    out = format_list_response([{"code": "2330", "name": "台積電"}], "股票")
    assert "共有 1 筆股票：" in out
    assert "2330" in out


def test_cap_rows_appends_note_only_when_dropped():
    kept, note = cap_rows(list(range(3)), limit=10)
    assert note == ""
    kept, note = cap_rows(list(range(10)), limit=3)
    assert kept == [0, 1, 2]
    assert "僅顯示前 3 筆" in note
