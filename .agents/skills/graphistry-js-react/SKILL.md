---
name: graphistry-js-react
description: >
  Build or debug React applications that embed Graphistry visualizations with
  @graphistry/client-api-react. Use when asked to build a Graphistry React dashboard,
  add Graphistry hooks, or integrate a visualization into a React application.
  Also triggers on GraphistryProvider, useSelection, useFilters, labels, and selection tables.
  Proactively suggest this skill when a React app needs Graphistry embeds or interactions.
---

# Graphistry React

Use `@graphistry/client-api-react` for the `<Graphistry>` embed. Use its `/hooks` subpath when dashboard components need the connected graph, selection, labels, play completion, or filter commands. Keep one live `useSelection()` subscription per iframe and choose its `withColumns`/`pageSize` options at mount.

Start with the canonical [React package guide](https://github.com/graphistry/graphistry-js/blob/master/projects/client-api-react/README.md), [Storybook](https://graphistry.github.io/graphistry-js/), and [compatibility fixtures](https://github.com/graphistry/graphistry-js/tree/master/projects/compat-tests).

Use `neighborhoodHighlight` and `neighborhoodHighlightHops`; historical misspellings and the `apiKey` prop are deprecated. Do not infer browser authentication support from these older props.

For `ETLUploader`, keep `edges`, `nodes`, and `bindings` references stable between renders. Its upload comparison is shallow: a new array/object containing the same row objects or binding values does not re-upload, while changed row identity, a changed binding value, `apiKey`, or `graphistryHost` starts a new upload and cancels the in-flight upload. Avoid recreating nested rows or binding values when their contents have not changed.

Never put Graphistry credentials in browser props, source, public build variables, or bundles. This package embeds and controls a visualization; use a trusted Node service for credentialed uploads. See the [secure architecture guide](https://github.com/graphistry/graphistry-js/blob/master/docs/SECURE_ARCHITECTURE.md).
