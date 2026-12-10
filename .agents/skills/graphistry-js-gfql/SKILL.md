---
name: graphistry-js-gfql
description: >
  Build and validate Graphistry GFQL ASTs in JavaScript or TypeScript. Use when asked to
  create GFQL queries in npm applications or construct typed query builders.
  Also triggers on @graphistry/js-upload-api/gfql, the JS `/gfql` builder `e_forward`, fromJSON, and GFQL wire format.
  Proactively suggest this skill when a JS/TS workflow needs to construct Graphistry queries.
---

# Graphistry JavaScript GFQL

Import builders and `fromJSON` from `@graphistry/js-upload-api/gfql`. Build ASTs locally and validate serialized input with the strict decoder before sending it to a compatible Graphistry service.

Use the [GFQL package guide](https://github.com/graphistry/graphistry-js/blob/master/projects/js-upload-api/README.md) as the canonical API and conformance reference. It documents the verified temporal-value behavior and known Python decoder differences; do not infer broader backend query execution support from client-side builders.

GFQL construction does not authorize access to data. Never place Graphistry credentials in browser code. See the [secure architecture guide](https://github.com/graphistry/graphistry-js/blob/master/docs/SECURE_ARCHITECTURE.md).
