---
name: graphistry-js-node
description: >
  Upload Graphistry files and datasets from trusted Node.js services with @graphistry/node-api.
  Use when asked to upload data from Node, configure a Graphistry npm client, or handle
  request timeouts and typed upload errors. Also triggers on @graphistry/node-api,
  Apache Arrow, setToken, and e_forward. Proactively suggest this skill when a server-side
  JavaScript app needs to publish Graphistry datasets.
---

# Graphistry Node.js

Use `@graphistry/node-api` from a trusted Node.js process to create files and upload datasets. Load credentials from a server secret manager or process environment; never copy them into browser applications, source examples, or public build variables.

For constructor request options, set `timeoutMs` and `signal` on `Client` or `ClientPKey`. Catch the exported `GraphistryApiError` subclasses when callers need to distinguish HTTP, network, timeout, abort, response, or authentication failures. The timeout covers waiting for response headers, not subsequent body parsing.

Follow the [Node package guide](https://github.com/graphistry/graphistry-js/blob/master/projects/node-api/README.md) and [Node API reference](https://graphistry.github.io/graphistry-js/node-tsdocs/). See also the [secure architecture guide](https://github.com/graphistry/graphistry-js/blob/master/docs/SECURE_ARCHITECTURE.md).
