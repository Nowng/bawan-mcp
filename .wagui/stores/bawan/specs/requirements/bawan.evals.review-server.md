---
id: bawan.evals.review-server
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Review Server
sources:
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 169
    endLine: 182
    digest: sha256:0930274d7310f0771d3249a02e5fa5bc870beedfc2d9cd974fd088095c8c813c
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 354
    endLine: 388
    digest: sha256:ee4c158bec15981280fd245c0963c179d91d4a831027e0c0415da1eac8498cc2
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 472
    endLine: 490
    digest: sha256:9de2eb9214b56223233840bb88315776b2a6278709fbe57a614ebe8fea02df2e
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 492
    endLine: 529
    digest: sha256:13bd6977df0f1c8beed8acf0851adf007f6f67e5f0e4ed9175cf4549e8ddb763
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 465
    endLine: 470
    digest: sha256:02c9e269808fb7fb48b6c9d7f5ffe6c7b44e52044fbc59123acc1efc959b4abc
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 316
    endLine: 351
    digest: sha256:3a9b2ce2dc6ba08be79ffa37ca47f4605f8249f07b7a0d95d6bff9243151d750
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 543
    endLine: 562
    digest: sha256:aa88287b4510aa073a7e62cba982a7c8ba09828a6d1dc020935259151cf3e670
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 442
    endLine: 536
    digest: sha256:e2f86f4becb37f9fbec4affc4f20cb1ab487ec29814ea4f186c9ba0ae779ca84
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 281
    endLine: 313
    digest: sha256:d2c1b22b586352cafe122897067800c646f0881593b9128bacbbf61254aed0dc
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 426
    endLine: 430
    digest: sha256:f6a969886c72678bc8ff882c20b2ab5e256bbaf677133a3cdcece019611d32e7
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 435
    endLine: 439
    digest: sha256:a340689d9822ad1eb78d7f6e800e41b5c6bf7f82a0e1f8184dadf989f648318b
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 244
    endLine: 266
    digest: sha256:f8b5437cf316f69a9e6d8aeb992cff15e48434b77b9eab041bd6c9b87a87ff30
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 269
    endLine: 278
    digest: sha256:ed532917f1f6160e85209c5110a6aa6c4988606ff930e539aa55ace2e8a924cf
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 146
    endLine: 166
    digest: sha256:5bec8d35da1e8943d176cb2be4247f8d507e0d06c3532dc83b4fc2a3644001ae
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 185
    endLine: 214
    digest: sha256:684e030f47efd521f5da27ca86ee4a4b74854b55366303eb0c3a929144c4c773
    certainty: static
  - path: bawan-mcp/bawan/evals/review/server.py
    startLine: 117
    endLine: 143
    digest: sha256:a022c32a7155d5f20a8b2863e7ff4a3ddd9bcc3cd60a1a1900a11edaf7e20b83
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

WHEN the app posts a trace annotation, THE REVIEW SERVER SHALL verify the body's trace_id is a known trace, replace that trace's validated annotation in the document, and RETURN a version-1 document with traces sorted by id, or RAISE ValueError for an unknown trace or invalid body; WHEN the map view is requested, THE REVIEW SERVER SHALL compute per-trace features, project them to 2-D with PCA, cluster with k-means, and RETURN the feature names, explained variance, loadings, cluster count, and one point per trace carrying its case id, coordinates, cluster, and case metadata; WHEN a GET request passes the Host check, THE REVIEW SERVER SHALL serve app.html for / and /index.html, the samples, annotations, graph, or patterns JSON for the matching /api routes, 404 for unknown routes, and 500 with the exception text if a handler raises, while keeping the server up; WHEN a POST request passes the Host check, THE REVIEW SERVER SHALL refuse cross-origin Origins, require an application/json Content-Type and a valid Content-Length no larger than the body limit, then save the JSON body through the review app for /api/annotations or /api/patterns, replying 400 for bad JSON or validation errors, 404 for unknown routes, and 500 for unexpected failures; IF a request's Host header is not 127.0.0.1 or localhost on the server's port, THEN THE REVIEW SERVER SHALL reply 403 with an error and refuse the request, so a DNS-rebinding page cannot reach the review UI; WHEN points are clustered, THE REVIEW SERVER SHALL run k-means with k-means++ seeding deterministically for the given seed, reassign empty clusters to the farthest point, and RETURN labels renumbered so cluster 0 has the smallest mean x, keeping colors steady across runs; WHEN invoked with --run pointing at a run folder, THE REVIEW SERVER SHALL reject folders without a traces/ subdirectory, build the review app, start the loopback HTTP server, print the URL, and serve until interrupted, closing the server on exit; WHEN the HTTP server is built for a review app, THE REVIEW SERVER SHALL return a request handler class that serves the review UI page and the samples/annotations/graph/patterns JSON API, refuses non-local Host headers and cross-origin writes, and reports handler errors as JSON 500 responses; WHEN a feature matrix is projected, THE REVIEW SERVER SHALL apply log1p and z-score scaling (constant columns stay zero), extract the top two principal components by SVD, fix each component's sign so its largest loading is positive (ties resolved deterministically), and RETURN the n x 2 coordinates, explained variance shares, and 2 x f loadings, or zero matrices when fewer than two rows; WHEN the app posts a trace annotation, THE REVIEW APP SHALL validate and merge it into the annotations document under a lock, write the file atomically, and RETURN ok with the save timestamp; WHEN the app posts a patterns document, THE REVIEW APP SHALL validate it against the failure-mode taxonomy rules, write patterns.json atomically under a lock, and RETURN ok with the save timestamp; WHEN the map view needs features for a trace, THE REVIEW SERVER SHALL return tool call count, tool error count (calls flagged is_error or whose JSON result status is 'error'), turn count, total tool-result characters, final-answer characters, and notional cost in USD, keyed by the feature-name order; WHEN the app needs outlier statistics for a trace, THE REVIEW SERVER SHALL return the trace's map-view features plus the maximum tool-result character count and the duration in milliseconds; WHEN an annotation payload is submitted, THE REVIEW SERVER SHALL reject unknown keys, require the verdict to be one of pass/fail/defer/unset (default unset), require string trace_note and updated, validate every span recursively, and RETURN the normalized annotation exactly as the app sent it, or RAISE ValueError; WHEN a patterns document is submitted, THE REVIEW SERVER SHALL require a failure_modes list whose entries each have a non-empty name, an optional string description, and a notes list where every reference has a string trace_id and an optional string-or-null span_id, and RETURN the document or RAISE ValueError; WHEN a span object is submitted, THE REVIEW SERVER SHALL verify it uses only known span keys, has an anchor whose field is one of the known anchor fields with an int-or-null msg, has int start/end satisfying 0 <= start < end, and has non-empty string id plus string quote/note/created/updated, and RETURN the normalized span or RAISE ValueError.

Derives from maverick.evals.review.server.apply-annotation, maverick.evals.review.server.build-graph, maverick.evals.review.server.do-get, maverick.evals.review.server.do-post, maverick.evals.review.server.host-ok, maverick.evals.review.server.kmeans, maverick.evals.review.server.main, maverick.evals.review.server.make-handler, maverick.evals.review.server.project-2d, maverick.evals.review.server.save-annotation, maverick.evals.review.server.save-patterns, maverick.evals.review.server.trace-features, maverick.evals.review.server.trace-stats, maverick.evals.review.server.validate-annotation, maverick.evals.review.server.validate-patterns, maverick.evals.review.server.validate-span