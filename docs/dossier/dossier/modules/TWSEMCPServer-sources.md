# Module TWSEMCPServer/sources

<a id="bawan.chips.institutional-client"></a>
### bawan.chips.institutional-client — Parse a published share count

- type: requirement
- ears: unwanted
- status: confirmed
- nature: business
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.chips.institutional-client.md
- citations:
- TWSEMCPServer/sources/institutional.py:65-70 (static) sha256:0c9c87a40642b7bcc89b5ad46dadef7c6a340de6c3bdc4b903b063fba1a0081a

IF a published share-count cell (e.g. "-1,234,000") does not parse as an integer, THEN THE BAWAN SERVER SHALL raise UpstreamFormatError, because such a cell means the source layout changed; otherwise it returns the count as an int.

Derives from twsemcp.sources.institutional.shares

<a id="bawan.marketdata.column-normalization"></a>
### bawan.marketdata.column-normalization — Column Normalization

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.marketdata.column-normalization.md
- citations:
- TWSEMCPServer/sources/columns.py:25-36 (static) sha256:0703e5d45c128c98cdbd2bbb8376e52deba5cda79eecc5c87c6eda5ae2b0ca19
- TWSEMCPServer/sources/columns.py:8-22 (static) sha256:7d5eba46b9681bf19bf50393948fb4b9051edbc3d0af3db94744650126396e65

WHEN a gateway needs specific columns of a reply, THE BAWAN SERVER SHALL find each required column by its published name instead of its position, so added or reordered columns keep working and a rename fails loudly; IF a required column is missing, THEN it SHALL raise UpstreamFormatError listing the missing names; WHEN a TWSE reply lists grouped columns, THE BAWAN SERVER SHALL prefix each field name with its group title (e.g. "融券/前日餘額"), keeping the bare name for untitled groups, and SHALL raise UpstreamFormatError when the group spans do not cover every field.

Derives from twsemcp.sources.columns.column-index, twsemcp.sources.columns.qualified-fields

<a id="bawan.platform.cache"></a>
### bawan.platform.cache — Cache Tiers

- type: requirement
- ears: event
- status: confirmed
- nature: technical
- origin: explicit
- confidence: 0.85
- store path: specs/requirements/bawan.platform.cache.md
- citations:
- TWSEMCPServer/sources/caching.py:25-29 (static) sha256:b9a5e6d4e66688c6df147e9e194a0918d04fed2964421667c35678b10ebedfe5
- TWSEMCPServer/sources/caching.py:14-17 (static) sha256:a4db0b570276b5e65aaab8e8f31d31f14f58904a80970cc90f6e81316d3a9987
- TWSEMCPServer/sources/caching.py:20-22 (static) sha256:66e7a16c11bf026f3d0f47ff101f6113d7234bbce14a29ec05e69101db38f054
- maverick-mcp/maverick/platform/cache.py:353-386 (static) sha256:11eb242c595ddd4f5a3292ba9481134052dc416783c72fc7b817df3c81a1a5a6
- maverick-mcp/maverick/platform/cache.py:479-481 (static) sha256:60f2702d2eb1e22d3868f20e317a0f7ea3a7678e3e8449f5cf15fab3b369bfe8
- maverick-mcp/maverick/platform/cache.py:471-477 (static) sha256:f265f8e929d8b50cae43a6e84cc2a96b17649f3e44b2d04c1e49637e9a6e1639
- maverick-mcp/maverick/platform/cache.py:444-450 (static) sha256:1e6e9db89ba86a5183b5b9362954a55605c4cfcb281b8258b6485c92b0274ed9
- maverick-mcp/maverick/platform/cache.py:100-113 (static) sha256:831594785e150adbf1e82c51db959c3e7a11c05e0952f9f85bb35162c2763a1d
- maverick-mcp/maverick/platform/cache.py:452-457 (static) sha256:d124cfaad0183dbe23ba1d35432983d52f85f4fe0f8d362e37c39f8e9de69095
- maverick-mcp/maverick/platform/cache.py:26-46 (static) sha256:e0faa6b38a22917432db17bf23afd91d54995144247699b0761fb6f6271ebf4c
- maverick-mcp/maverick/platform/cache.py:459-465 (static) sha256:6c4ffa2f3ac42087c2c26cb478fd3f72a3d18b78f1a5c217bffd29d55dcf34a2
- maverick-mcp/maverick/platform/cache.py:411-433 (static) sha256:650fe669e354b285886c575d6a0b24c56cd91e736344872d7278726bbd740490
- maverick-mcp/maverick/platform/cache.py:89-94 (static) sha256:412849ec469c6e13dce9ecec7b16b501e50a733d50e8184243373a3e1c07994a
- maverick-mcp/maverick/platform/cache.py:66-75 (static) sha256:26ac4c2519df1733d5beee0ef593847b1a4e24a7ab0eed79932c7b29123477ba
- maverick-mcp/maverick/platform/cache.py:77-80 (static) sha256:956a3c2cf47091e087e698a6fcf5c172f4472ce833eac3ffe36a514fe743fbca
- maverick-mcp/maverick/platform/cache.py:310-321 (static) sha256:d2d2ee13be49a9ed961a58774a73459b1472bc41332f800c5251738f6d88a5f9
- maverick-mcp/maverick/platform/cache.py:272-296 (static) sha256:c3332f2f28f180b0e17f26e65f2484b70e8f31c93094b4f020d3db9c50bbb0b9
- maverick-mcp/maverick/platform/cache.py:391-409 (static) sha256:8e7d9c47937426f30786c9530bb1d55d73aee809bd30eccfc85a545d4c9e3627
- maverick-mcp/maverick/platform/cache.py:467-469 (static) sha256:d15de06f8c0aaf82194c0de286541874265fcdc24cacf1a87a97266b72122df8
- maverick-mcp/maverick/platform/cache.py:435-442 (static) sha256:7b904b8f2fddba29bc5aaa7d97845706082839437dbb6b0456776078cefa3370

WHEN the gateway caches a one-day report requested by YYYYMMDD, THE BAWAN SERVER SHALL keep an empty (latest) or today-or-later date for 600 seconds and a past day for 3600 seconds, since the latest day moves once the evening publication arrives; WHEN the gateway caches a reply covering one calendar month, THE BAWAN SERVER SHALL keep it for 120 seconds when that month is the current Taipei month (it still grows), otherwise 3600 seconds (a finished month never changes); WHEN the gateway caches a reply covering one calendar year, THE BAWAN SERVER SHALL keep the current Taipei year's reply for 120 seconds and a past year's reply for 3600 seconds; WHEN the Cache facade is constructed, THE CACHE FACADE SHALL always activate the memory tier, use an injected or settings-built Redis client as the second tier (in which case SQLite is not built), and otherwise fall back to the SQLite tier when cache.enabled, assembling the ordered tier list accordingly; WHEN the cache is cleared, THE TIERED CACHE SHALL clear every active tier; WHEN a caller supplies a glob pattern, THE TIERED CACHE SHALL delete matching versioned keys from every tier and RETURN the maximum per-tier removal count as an approximation of the distinct keys removed; WHEN a caller deletes a key, THE TIERED CACHE SHALL remove the versioned key from every active tier and RETURN True if any tier reported a removal; WHILE the memory store exceeds max_items or max_bytes, THE MEMORY TIER SHALL first drop all expired entries, then evict oldest-expiry-first entries until both the item count and total payload byte size are within their limits; WHEN a caller checks a cache key, THE TIERED CACHE SHALL RETURN True if any active tier holds the versioned key, and False otherwise; WHEN a cache key is generated, THE KEY GENERATOR SHALL append kwargs sorted by name to the base (so argument order never affects the key) and collapse keys longer than 250 characters to base:SHA-256-digest; versioning is owned solely by the Cache facade, so callers must not prepend their own version prefix; WHEN a caller requests a list of keys, THE TIERED CACHE SHALL RETURN a mapping containing only the keys that resolved to a non-None cached value; WHEN a caller looks up a cache key, THE TIERED CACHE SHALL search the memory tier and then the persistent tier in order, deserialize and RETURN the first hit while back-filling the memory tier with the entry's remaining lifetime, or RETURN None when no tier holds the key; WHEN a fnmatch pattern is deleted from the memory tier, THE MEMORY TIER SHALL remove every matching key under the lock and RETURN the number removed; WHEN a memory-tier entry is read, THE MEMORY TIER SHALL delete it and report a miss if its expiry has passed, otherwise return the payload and expiry under the lock; WHEN the memory tier stores a value, THE MEMORY TIER SHALL record it with an absolute expiry of now + ttl and immediately run dual-limit eviction; WHEN a pattern is deleted from the Redis tier, THE REDIS TIER SHALL use SCAN+DELETE when the client exposes scan_iter, otherwise fall back to fnmatch against the locally tracked set of keys this tier wrote (minimal test fakes don't implement SCAN), delete the matches, and RETURN the deleted count; WHEN the Redis tier reads a key, THE REDIS TIER SHALL derive the expiry from pttl (preferred) or ttl, anchoring the check time before the TTL request so its roundtrip cannot extend the entry's life; a reported -1 (nonexpiring value) is served with expiry 0.0 rather than an invented lifetime, a missing TTL API falls back to the default TTL, and non-positive or already-passed expiries are misses; IF a tier's backend raises (e.g. sqlite3.OperationalError under contention), THEN log a warning and treat the call as a miss/no-op returning None, because a cache must never fail the request it accelerates; WHEN a caller provides a key-value mapping, THE TIERED CACHE SHALL write each entry through the cache set path with the supplied TTL; WHEN a caller stores a value under a key, THE TIERED CACHE SHALL serialize the value and write it to every active tier using the supplied TTL or the configured default TTL.

Derives from twsemcp.sources.caching.day-cache-ttl, twsemcp.sources.caching.month-cache-ttl, twsemcp.sources.caching.year-cache-ttl, maverick.platform.cache.cache-init, maverick.platform.cache.clear, maverick.platform.cache.delete-pattern, maverick.platform.cache.delete, maverick.platform.cache.evict-locked, maverick.platform.cache.exists, maverick.platform.cache.generate-cache-key, maverick.platform.cache.get-many, maverick.platform.cache.get, maverick.platform.cache.memory-tier-delete-pattern, maverick.platform.cache.memory-tier-get-with-expiry, maverick.platform.cache.memory-tier-set, maverick.platform.cache.redis-tier-delete-pattern, maverick.platform.cache.redis-tier-get-with-expiry, maverick.platform.cache.safe-tier-call, maverick.platform.cache.set-many, maverick.platform.cache.set
