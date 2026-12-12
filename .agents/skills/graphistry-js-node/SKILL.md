---
name: graphistry-js-node
description: >
  Upload Graphistry files and datasets from trusted Node.js services with @graphistry/node-api.
  Use when asked to upload data from Node, configure a Graphistry npm client, or handle
  request timeouts, typed upload errors, and server-side Cypher queries against uploaded datasets.
  Also triggers on @graphistry/node-api, client.gfql(datasetId, cypher), Cypher queries against
  uploaded datasets, Apache Arrow, and setToken. Proactively suggest this skill when a server-side
  JavaScript app needs to publish Graphistry datasets.
---

# Graphistry Node.js

Use `@graphistry/node-api` from a trusted Node.js process to create files and upload datasets. Load credentials from a server secret manager or process environment; never copy them into browser applications, source examples, or public build variables.

For constructor request options, set `timeoutMs` and `signal` on `Client` or `ClientPKey`. Catch the exported `GraphistryApiError` subclasses when callers need to distinguish HTTP, network, timeout, abort, response, or authentication failures. In particular, `GraphistryHttpError` represents a non-success HTTP status and retains parsed response details; `GraphistryAuthError` represents rejected credentials or an authentication response without a token. Both extend `GraphistryApiError` and expose structured fields such as `kind`, `status`, `url`, `response`, and `cause` where available. The timeout covers waiting for response headers, not subsequent body parsing.

For server-side Cypher, call `client.gfql(datasetId, cypher, { format: 'json' })` on `Client` or `ClientPKey`. The Cypher string is sent unchanged to the server, which handles parsing and validation; server failures use the existing typed API errors. JSON results are parsed; CSV and Parquet return archive bytes as an `ArrayBuffer`. The endpoint does not accept a separate `params` object. See the [upload API query guide](https://github.com/graphistry/graphistry-js/blob/master/projects/js-upload-api/README.md#server-side-cypher-queries).

Follow the [Node package guide](https://github.com/graphistry/graphistry-js/blob/master/projects/node-api/README.md) and [Node API reference](https://graphistry.github.io/graphistry-js/node-tsdocs/). See also the [secure architecture guide](https://github.com/graphistry/graphistry-js/blob/master/docs/SECURE_ARCHITECTURE.md).
