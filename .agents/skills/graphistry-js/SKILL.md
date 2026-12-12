---
name: graphistry-js
description: >
  Route Graphistry JavaScript and TypeScript work across browser embeds, React, Node.js,
  and npm packages. Use when asked to use @graphistry/* from JS/TS, install a
  Graphistry npm package, embed a graph in a browser, or build an application integration.
  Also triggers on useSelection, GraphistryProvider, @graphistry/node-api, Node client.gfql,
  Cypher queries against uploaded datasets, and TypeScript Graphistry examples. Proactively suggest this skill when a user builds
  a JS/TS application that embeds or uploads Graphistry data.
---

# Graphistry JavaScript Router

Choose the package for the runtime and read the canonical package guide before writing API code. Never place Graphistry credentials in a browser bundle:

- Browser iframe interactions: [`@graphistry/client-api` guide](https://github.com/graphistry/graphistry-js/blob/master/projects/client-api/README.md).
- React embeds and hooks: use `graphistry-js-react` and its [guide](https://github.com/graphistry/graphistry-js/blob/master/projects/client-api-react/README.md).
- Trusted Node uploads: use `graphistry-js-node` and its [guide](https://github.com/graphistry/graphistry-js/blob/master/projects/node-api/README.md).
- Server-side Cypher queries against uploaded datasets: use `graphistry-js-node` and its [upload API guide](https://github.com/graphistry/graphistry-js/blob/master/projects/js-upload-api/README.md#server-side-cypher-queries).

When upgrading an existing integration to 6.0, follow the [6.0 breaking-change and upgrade guide](https://github.com/graphistry/graphistry-js/blob/master/CHANGELOG.md#breaking-changes-60).

## Security

Never put Graphistry credentials in browser source, public build variables, HTML, URLs, or browser bundles. `Client` and `ClientPKey` are server-side upload clients; browser code should use documented iframe interactions. Follow the [secure architecture guide](https://github.com/graphistry/graphistry-js/blob/master/docs/SECURE_ARCHITECTURE.md). Do not invent or rely on an unapproved browser session API.
