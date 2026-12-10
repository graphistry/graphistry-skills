---
name: graphistry-js
description: >
  Route JavaScript and TypeScript work using Graphistry packages. Use for @graphistry/*,
  browser embeds, React integrations, Node uploads, or GFQL query construction; select the
  package by runtime and send package-specific work to graphistry-js-react, graphistry-js-node,
  or graphistry-js-gfql when those skills are available.
---

# Graphistry JavaScript Router

Choose the package for the runtime:

- Browser iframe interactions: [`@graphistry/client-api` guide](https://github.com/graphistry/graphistry-js/blob/master/projects/client-api/README.md).
- React embeds and hooks: use `graphistry-js-react` and its [guide](https://github.com/graphistry/graphistry-js/blob/master/projects/client-api-react/README.md).
- Trusted Node uploads: use `graphistry-js-node` and its [guide](https://github.com/graphistry/graphistry-js/blob/master/projects/node-api/README.md).
- JavaScript GFQL builders: use `graphistry-js-gfql` and its [guide](https://github.com/graphistry/graphistry-js/blob/master/projects/js-upload-api/README.md).

## Security

Never put Graphistry credentials in browser source, public build variables, HTML, URLs, or browser bundles. `Client` and `ClientPKey` are server-side upload clients; browser code should use documented iframe interactions. Follow the [secure architecture guide](https://github.com/graphistry/graphistry-js/blob/master/docs/SECURE_ARCHITECTURE.md). Do not invent or rely on an unapproved browser session API.
