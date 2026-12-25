---
id: bawan.platform.serde
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Serialization Cascade
sources:
  - path: bawan-mcp/bawan/platform/serde.py
    startLine: 229
    endLine: 264
    digest: sha256:df26581a0fbfa003eccdf339681ca11271416b2408769d154ea612f24c8d0b15
    certainty: static
  - path: bawan-mcp/bawan/platform/serde.py
    startLine: 158
    endLine: 213
    digest: sha256:d51c92e18db1be298c7af3f5f2d3fd528e417c30d9d52d23e01c254a646ea56e
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

WHEN a payload is deserialized, THE SERIALIZATION CASCADE SHALL first decompress payloads sniffed as zlib (falling through when the body is not valid zlib), then try msgpack, then JSON, raising ValueError when none of the three formats parse, and reconstruct tagged DataFrame envelopes — including dicts of DataFrames — back into DataFrames; WHEN a value is serialized, THE SERIALIZATION CASCADE SHALL pack DataFrames and dicts containing DataFrames as msgpack+zlib at compression level 1 with index, column, and dtype round-tripping and timezone normalization, degrading a DataFrame to the JSON envelope instead of raising when msgpack packing fails, pack plain msgpack-safe values with plain msgpack, and fall back to JSON with a default handler for datetime, date, Timestamp, Series, and set.

Derives from maverick.platform.serde.deserialize, maverick.platform.serde.serialize