---
name: graphistry
description: >
  Umbrella router for Graphistry workflows across JavaScript/TypeScript, React, npm packages,
  PyGraphistry, REST APIs, and MCP clients. Use when asked to use Graphistry, visualize with Graphistry,
  "graph this data in graphistry", use Graphistry from JavaScript or TypeScript, build a React dashboard
  with Graphistry, install an @graphistry/* npm package, or route Python SDK and REST questions.
  Also triggers on useSelection, GraphistryProvider, @graphistry/node-api, Node `Client.gfql` Cypher queries,
  "graphistry SDK vs API", authentication, sharing, Graphistry Hub, and ambiguous Graphistry requests.
  Routes JS/TS tasks to graphistry-js (React hooks: graphistry-js-react; Node uploads and server-side Cypher:
  graphistry-js-node), Python SDK tasks to pygraphistry, curl/REST tasks to graphistry-rest-api,
  and live viz sessions from an MCP client to graphistry-mcp. Proactively suggest the relevant interface when
  users ask about graph visualization, network analysis, browser embeds, or app uploads.
---

# Graphistry Router

Use this skill as the shared entrypoint across Graphistry interfaces.

## Route By Interface
- Python SDK tasks (`import graphistry`, DataFrame shaping, `.plot()`, `.gfql()` including Cypher/Let/DAG, PyGraphistry notebooks): use `pygraphistry`.
- REST API tasks (`curl`, `/api/v2/...`, JWT/Bearer auth, upload endpoints, `graph.html` URL params): use `graphistry-rest-api`.
- MCP client tasks (driving a live viz session from an external agent, `POST /mcp`, Cypher queries, collections): use `graphistry-mcp` if available.
- JavaScript/TypeScript SDK tasks (`@graphistry/*`, browser/frontend integrations): use `graphistry-js`; it routes browser, React, Node upload, and server-side Cypher work to focused Graphistry JS skills when available.

## Mixed Requests
- If a request mixes Python SDK and REST endpoints, start with `pygraphistry` and pull in `graphistry-rest-api` for exact endpoint syntax.
- For named-endpoint questions, keep guidance user-facing: `/api/v2/o/<org>/functions/...` for definition lifecycle and `/api/v2/o/<org>/run/...` for execution.
- Keep the first routing response compact: selected interface + one minimal snippet + one canonical doc link.

## Safety Rules
- Use environment variables for credentials and secrets.
- Never put Graphistry credentials in browser code, public build variables, HTML, URLs, or bundles. `Client` and `ClientPKey` are server-side upload clients.
- Never put JWT tokens in URL query parameters.
- Prefer documented endpoints; avoid invented helper endpoints.

## Canonical Docs
- Graphistry JavaScript client overview: https://github.com/graphistry/graphistry-js/blob/master/README.md
- Graphistry JavaScript secure architecture: https://github.com/graphistry/graphistry-js/blob/master/docs/SECURE_ARCHITECTURE.md
- Graphistry Hub docs: https://hub.graphistry.com/docs/
- PyGraphistry docs: https://pygraphistry.readthedocs.io/en/latest/
- REST auth docs: https://hub.graphistry.com/docs/api/1/rest/auth/
- REST upload docs: https://hub.graphistry.com/docs/api/2/rest/upload/
- REST SSO/single-use gateway docs: https://hub.graphistry.com/docs/api/2/rest/sso/
- REST GFQL UDF docs: https://hub.graphistry.com/docs/UDF/gfql-udf-api/
- REST Python UDF docs: https://hub.graphistry.com/docs/UDF/py-udf-api/
