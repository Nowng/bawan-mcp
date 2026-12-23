# Module TWSEMCPServer/toolkit

<a id="bawan.platform.response-limit"></a>
### bawan.platform.response-limit — Cap tool reply size with truncation notice

- type: requirement
- ears: unwanted
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.response-limit.md
- citations:
- TWSEMCPServer/toolkit/response_limit.py:19-22 (static) sha256:c56332204b1f214667a2b1b7e5e150088fbbb008cd865e3e429ac808805954fd

IF a serialized reply of a limited text tool (all tools by default) exceeds max_size bytes, THEN THE RESPONSE-LIMIT MIDDLEWARE SHALL keep the leading text cut at a UTF-8 boundary and append the localized truncation notice, while error replies are raised rather than truncated.

Derives from twsemcp.toolkit.response-limit.response-limit

<a id="bawan.platform.structured-output"></a>
### bawan.platform.structured-output — Return text plus structured content

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.structured-output.md
- citations:
- TWSEMCPServer/toolkit/structured.py:33-35 (static) sha256:5b39ad3b053486eed6c95bc47956169e0a790eb6601ad5dc7a82e7b36147b729

WHEN a tool has a structured result, THE STRUCTURED-REPLY BUILDER SHALL return a ToolResult that keeps the human-readable text as its content and carries the result's JSON serialization as structuredContent.

Derives from twsemcp.toolkit.structured.structured-reply

<a id="bawan.platform.tool-decorators"></a>
### bawan.platform.tool-decorators — Report tool failures as localized MCP ToolError

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.tool-decorators.md
- citations:
- TWSEMCPServer/toolkit/decorators.py:18-71 (static) sha256:f43414df4a1c7ed27794fe6fb1ab8a220f19a55e4b1994c786d0aca787bbc116
- TWSEMCPServer/toolkit/decorators.py:47-68 (static) sha256:6007a8f07fc07f0b3517fdd5b469ffc4070ea3ddd0975bba9137c86721f18558

WHEN applied to a tool function, THE BAWAN TOOL-ERROR DECORATOR SHALL keep the tool a plain sync function that FastMCP runs in a worker thread and make it report failures as an MCP ToolError carrying the localized query-failed message instead of a success-looking string or FastMCP's generic English text; IF the tool raises, THEN the decorator SHALL let a ToolError pass through unchanged, convert an InvalidArgument into a ToolError with its own message, and for any other exception log it (including the code argument when use_code_param is set) and raise a ToolError with the localized query-failed message.

Derives from twsemcp.toolkit.decorators.handle-api-errors, twsemcp.toolkit.decorators.wrapper

<a id="bawan.platform.tool-factory"></a>
### bawan.platform.tool-factory — Register company and list tools from specs

- type: requirement
- ears: event
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.tool-factory.md
- citations:
- TWSEMCPServer/toolkit/factory.py:72-91 (static) sha256:529cb40b8af4899d5f2956ff2823edaf71c61714ab34b7c098d8141e6c4bb537
- TWSEMCPServer/toolkit/factory.py:94-124 (static) sha256:77d11f9e9db68b21096e9313eb1e96b72b9790df38ab7689383a840e48bad112
- TWSEMCPServer/toolkit/factory.py:102-109 (static) sha256:84cdf05b5dee3714b98337f331c8538d624ff400f7d1bf692726325e549513ff
- TWSEMCPServer/toolkit/factory.py:80-86 (static) sha256:2ba5a47ff54a0bef0cec20df6827bd9200db07b06b11b4a77c057e24868b1791

WHEN given a company or list tool spec, THE BAWAN TOOL FACTORY SHALL register the matching MCP tool and return the registered function — a company lookup that fetches a company's row from the endpoint by stock code and returns either the 查無公司代號 message carrying the spec's empty_data_type or the row's properties formatted multiline, or a list tool whose signature is its schema (a name parameter only when the spec filters on a field) — wrapping both with code-aware API-error handling; WHEN rendering fetched rows, it SHALL return the 查無 message when there are no rows, otherwise optionally normalize every row, substring-filter on the spec's filter field when a name filter is given, and format the result with the spec's label, formatter, limit, and offset.

Derives from twsemcp.toolkit.factory.create-company-tool, twsemcp.toolkit.factory.create-list-tool, twsemcp.toolkit.factory.render, twsemcp.toolkit.factory.tool-fn

<a id="bawan.platform.tool-params"></a>
### bawan.platform.tool-params — Require date arguments to name real days

- type: requirement
- ears: unwanted
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.tool-params.md
- citations:
- TWSEMCPServer/toolkit/params.py:21-28 (static) sha256:819c5c8942aa0e494f6df38170e7a1e73b6f128b022031c298a729d36b6a4836

IF a date argument matches the eight-digit pattern but does not name an existing Gregorian calendar day, THEN THE BAWAN CALENDAR-DATE VALIDATOR SHALL reject it with 日期不存在, since the pattern alone admits impossible values like 20261301; empty values (TradingDate's default) pass through unchanged.

Derives from twsemcp.toolkit.params.calendar-date

<a id="bawan.platform.tool-validation"></a>
### bawan.platform.tool-validation — Re-word argument validation errors in Chinese

- type: requirement
- ears: unwanted
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.tool-validation.md
- citations:
- TWSEMCPServer/toolkit/validation.py:91-98 (static) sha256:53e433e5824bb05321b41f13ad07654001f3179081de01592636da486cdf67e6

IF a tool call fails argument validation and the underlying cause is a pydantic ValidationError, THEN THE VALIDATION MIDDLEWARE SHALL raise a ToolError joining every error's Chinese description with "；"; any other exception — including a ValidationError whose cause is not pydantic — propagates unchanged.

Derives from twsemcp.toolkit.validation.on-call-tool
