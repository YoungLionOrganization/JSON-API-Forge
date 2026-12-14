# FastAPI Declarative Features

Custom endpoints expose FastAPI behavior without writing a router for every endpoint: methods, path parameters, headers/query/cookies, JSON Schema input, dependencies, tags, summaries, descriptions, deprecation, OpenAPI extras and response kinds.

Response kinds include JSON, text, HTML, redirect, stream, file and empty. v0.4.1 uses FastAPI-compatible JSON encoding before `JSONResponse`, avoiding the deprecated `ORJSONResponse` path while preserving datetime/UUID/model serialization.

Explicit `public` endpoints receive an OpenAPI `security: []` override. Private endpoints remain under project authentication. Internal dependency/default parameters are hidden from generated public signatures/operation IDs.

Custom JSON hooks receive UTF-8 JSON. Invalid encoding, unpaired surrogates,
non-finite numbers and integers outside −2^63 through 2^64−1 return HTTP 400
before the hook runs. Send larger exact identifiers as strings. Event size
counts compact UTF-8 JSON bytes without ASCII escaping. Invalid Unicode and
non-finite event values return 400 before fanout. Over-budget events return
413. Float exponent formatting can change the byte count at the boundary.
