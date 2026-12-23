from pydantic import BaseModel

from bawan.platform.structured import output_schema, structured_reply


class Quote(BaseModel):
    code: str
    price: int


def test_output_schema_is_a_dict_without_titles():
    schema = output_schema(Quote)
    assert isinstance(schema, dict)
    assert "title" not in schema


def test_structured_reply_carries_text_and_structured_content():
    out = structured_reply("ok", Quote(code="2330", price=1000))
    # fastmcp 4.1.3 coerces a string `content` into [TextContent(text=...)]; assert
    # the carried text rather than the raw string (brief's `== "ok"` predates this
    # coercion — see ledger Ruling for Task 8).
    assert out.content[0].text == "ok"
    assert out.structured_content == {"code": "2330", "price": 1000}
