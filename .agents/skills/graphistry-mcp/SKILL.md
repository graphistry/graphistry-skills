---
name: graphistry-mcp
description: "Drive a live Graphistry visualization session from any MCP client, or save rows the client already has as a new graph. Covers connecting to the viz MCP endpoint, personal-key and JWT auth, session ownership, the tool surface, and the Cypher subset the server runs. Use when an external agent must query or recolor the graph a user is currently looking at, one it opened with create_session, or save rows it holds as a new graph."
---

# Graphistry MCP

## Scope

Use this skill to operate a **live Graphistry visualization session** from an MCP client: inspect
its schema, run Cypher queries against it, and create colored collections the user sees update in
their browser. The session can be one the user has open, or one the client opened with
`create_session`. It also covers `create_graph`, which saves rows you already have as a new graph.

Needs a server whose `create_collection` accepts Cypher. On an older server `create_collection`
fails with "requires JSON GFQL" and `get_session_info` has no `Node id column:` line. A server whose
`create_collection` description does not mention queries that return node ids colors those through
an id list instead (Coloring).

## Connect

Streamable HTTP at `POST /mcp`. Send the credential on `tools/call` as
`Authorization: Bearer <key_id>:<key>` (a personal key, which does not expire; create one at
`/users/personal/key/`) or `Authorization: Bearer <jwt>` (expires in about an hour). `initialize`
returns an `Mcp-Session-Id` header; send it back as `mcp-session-id` on every request, and when the
server answers `404` for it, reinitialize and retry.

Tools other than `list_sessions`, `create_session` and `create_graph` take the `session_id` of a
live session. Pass the `session_id` you were given rather than discovering one:
`list_sessions` returns bare ids and can be empty while the session is alive. Only the session's
owner may change collections. With only a dataset id and no `session_id`, `create_session` opens a
session you own without a browser and returns its `session_id`, `url`, and `expires_in_s`. Loading
can take about 2 minutes, so give the call at least 240 s; after a client timeout, no reply, or a
gateway `502` or `504`, wait about 2 minutes before calling again, since the earlier call may still
finish. After changing the session, prefix the `url` path with the server's host (the host of the
MCP endpoint) and give it to the user to open, signed in as the same user, before `expires_in_s`
runs out: their usual link to the graph does not show your collections. Reuse the session rather
than opening one per question. At the cap, reuse a session the error lists only if its dataset
matches yours, ignoring hyphens; otherwise tell the user. On a server without that tool, ask the
user to open the graph.
A `410` means the owner's tab closed, a session you created passed `expires_in_s`, or the lookup
failed; retry once, then call `create_session` again for a session you created, recreate its
collections, and give the user the new `url` on the server's host. Curl and client-config examples,
every status code, and timeouts are in `references/connection.md`.

## Tool surface

Open (only when you have a dataset id and no `session_id`):

| Tool | Required | Optional |
|---|---|---|
| `create_session` | `dataset_id` | — |

Read:

| Tool | Required | Optional |
|---|---|---|
| `list_sessions` | — | — |
| `get_session_info` | `session_id` | — |
| `query_graph` | `session_id`, `gfql_operations` | `output_type` (`shape` default, `nodes`, `edges`, `all`), `format` |
| `list_collections` | `session_id` | — |

Mutate (these change what the user sees):

| Tool | Required | Optional |
|---|---|---|
| `create_collection` | `session_id`, `name`, `gfql_operations`, and one of `node_color` / `palette` | the other of `node_color` / `palette`, `description` |
| `update_collection` | `session_id`, `collection_id` | `name`, `node_color`, `palette` |
| `delete_collection` | `session_id`, `collection_id` | — |
| `reorder_collections` | `session_id`, `order` | — |
| `reset_collections` | `session_id` | — |

`create_collection` keeps at most 10 collections, dropping the bottom one, replaces any collection
of the same name, and returns a cached result for an identical call repeated within 30 seconds. Every
change through these tools replaces the session's whole collection list, so collections the user
made in the browser are removed. `list_collections` reports only collections these tools
created, and it is emptied when the user's socket reconnects.

`gfql_operations` is a string holding one Cypher query. Send Cypher only, never JSON, even when an
error mentions JSON. `order` lists collection ids
top-to-bottom; the first renders on top. For a solid color pass a hex `node_color`; use `palette`
only when a named palette is explicitly requested. On `update_collection`, omit a field to leave
it unchanged — do not pass `null`.

Create (no `session_id`; saves a new graph owned by the credential's user):

| Tool | Required | Optional |
|---|---|---|
| `create_graph` | `edges` (row objects), `source`, `destination` (the edge columns holding the two ids) | `nodes` (row objects) with `node_id`, `name`, `visibility` (`private` default, `anyone_with_link`) |

Use `create_graph` only when the user asks to graph rows that are not in an open graph. Send the
user's real rows, never invented or sample ones, and say so when only part was sent. One call
carries about 1 MB; for larger data or a file you cannot read, point the user to a PyGraphistry
upload. A `413` on a smaller call usually means the server could not verify the credential: renew
it if needed and send the same rows once more. If it repeats with a credential that works, the
server or a proxy has a lower limit. Send ids with leading zeros or more than 15 digits as text and
dates as ISO 8601 text, in one format per column. Leave `visibility` out unless the user agrees
that anyone with the link can see the data. Give the user the returned `url` on their Graphistry
server, and name any `renamed_columns` or `text_columns` in the reply. A refusal names the row and
column and leaves no graph behind: fix it and call again, one call at a time. When an error says an
empty or unfinished graph may be left, tell the user, with its id if given, and retry at most once:
a retry makes a separate graph. When no reply comes back, or only a gateway error such as `502` or
`504`, the graph may have been saved in full: ask the user to check their account before calling
again. To color or query the new graph, pass its `dataset_id` to `create_session` and use the
`session_id` it returns; give the user that session's `url` so they see your collections. On a
server without `create_session`, the user opens the graph and the other tools need the `session`
value from its address. On a server that does not list `create_graph` in `tools/list`,
say so and point to a PyGraphistry upload.

## Query in Cypher

Write every query as one read-only Cypher string. Graphistry runs a **subset of openCypher**:
the server transpiles it into
[GFQL](https://github.com/graphistry/pygraphistry), Graphistry's open-source graph query
language, and runs that.

**At most one relationship per query, always directed:** `(a)-[e]->(b)` or `(a)<-[e]-(b)`,
counting every `MATCH` and `OPTIONAL MATCH`. Undirected patterns, any variable length (`[*]`,
`[*1..n]`), and a second relationship anywhere in the query, such as `(a)-->(b)-->(c)`, can return
wrong rows without an error: go one directed hop per query, collect the ids, and start the next
hop from `WHERE toString(a.<id_column>) IN [...]`. `query_graph` adds a warning to its reply when a
query uses one of these shapes; that reply is not an answer until checked one hop at a time.

Most other unsupported queries fail with an error, but these mistakes also return wrong rows
without one:

- A value of the wrong type for the column, from its type in `get_session_info`. A `date` column
  takes an ISO string, `e.time >= '2023-12-09'`; a number column takes a number, `n.score > 10`,
  and an epoch column an epoch number in its unit: check its range first, since seconds against
  milliseconds match everything or nothing. A quoted number, or a date written for a column of
  another type, matches nothing.
- A number stored as text (`string` in `get_session_info`), which sorts and compares as text.
  Convert it with `toFloat()` after dropping blanks, for sorting and for comparisons:
  `MATCH (n) WHERE n.rank IS NOT NULL AND n.rank <> '' WITH n.<id_column> AS id, toFloat(n.rank) AS r
  RETURN id, r ORDER BY r DESC`, or `... WITH n WHERE toFloat(n.rank) > 5 RETURN n`.
  A null sorts first, and an empty string or any other word such as `n/a` fails the conversion
  rather than becoming null: exclude each one by value first.
- An id compared across types. An id from the user or from another query's list can be text while
  the id column holds numbers, or the reverse, and a whole-number id longer than 15 digits comes
  back rounded. Compare ids as text on both sides: filter with
  `WHERE toString(n.<id_column>) IN ['...']` or `WHERE toString(nodeId) IN ['...']`, and in a query
  you only read, collect `toString(n.<id_column>)`, or `toString(nodeId)` after a `CALL`. A query
  you color returns ids as stored (Coloring).
- A ranking that keeps only the top row, such as the highest degree or the largest community, which
  silently drops anything tied with it. Group by the score so ties stay together,
  `WITH degree, collect(toString(nodeId)) AS ids ORDER BY degree DESC LIMIT 3 RETURN degree, ids`.
  For a top N, say when the rows at the cutoff tie.
- A backslash in a string literal, which `NOT` or `OR` reads twice. Write a regex dot as `[.]`, or
  use `STARTS WITH` or `CONTAINS`: `NOT n.ip =~ '10[.].*'`.
- A pattern in `WHERE`, such as `WHERE NOT (n)-[]->()`, under an aggregate; `collect()` is an
  aggregate too. Count nodes with a pattern with `MATCH (n)-[]->() RETURN count(DISTINCT n)`, and
  nodes without one with `CALL graphistry.degree() YIELD nodeId, degree_out WITH nodeId, degree_out
  WHERE degree_out = 0 RETURN count(*)`; collect through `WITH`:
  `MATCH (n) WHERE NOT (n)-[]->() WITH n.<id_column> AS id RETURN collect(id) AS ids`.

A failed query's error names its cause in brackets. Fix what it names and call again, at most three
times, then report the last error. For `column-not-found`, fix the name from the columns the error
lists; if the column the request needs is not there, including one `get_session_info` lists but the
error does not, say plainly it cannot be done instead of using another column. Degree through
`CALL graphistry.degree()` is the same measure, not a substitution. Never retry with an invented
operation name. A `Fatal CUDA error` (such as `cudaErrorIllegalAddress`) or a cuDF load error is a
transient server fault, not a query error: repeat the same call once, even when the message says
not to retry, and report it only if it fails again.

`<id_column>` below is the column on the `Node id column:` line of `get_session_info`; filtering
another column by id matches nothing. A column named `id` that is not on that line can be a row
number the server adds (0 to N-1), not an id. Copy each id exactly as returned, and never strip a
prefix or reshape an id to fit another column.

```cypher
MATCH (n) RETURN count(DISTINCT n.kind) AS k
MATCH (n) RETURN n.kind AS v, count(*) AS c ORDER BY c DESC LIMIT 20
MATCH ()-[e]->() RETURN e.rel AS v, count(*) AS c ORDER BY c DESC LIMIT 20
MATCH (n) WHERE n.score > 10 RETURN n.<id_column> AS id, n.score AS s ORDER BY s DESC LIMIT 10
MATCH (a)-[e]->(b) WHERE e.rel = 'mentions' RETURN DISTINCT b.<id_column> AS id
CALL graphistry.degree() YIELD nodeId, degree RETURN nodeId, degree ORDER BY degree DESC LIMIT 10
CALL graphistry.igraph.pagerank() YIELD nodeId, pagerank RETURN nodeId, pagerank ORDER BY pagerank DESC LIMIT 10
CALL graphistry.igraph.community_multilevel({directed: false}) YIELD nodeId, community_multilevel
  RETURN community_multilevel AS community, count(*) AS size ORDER BY size DESC LIMIT 10
```

A `CALL` cannot be followed by `MATCH` or another `CALL`. To rank nodes within a community or combine
an algorithm with node columns, write it as a column in one query:

```cypher
GRAPH g = GRAPH { CALL graphistry.degree.write() }
GRAPH h = GRAPH { USE g CALL graphistry.igraph.community_multilevel.write({directed: false}) }
USE h MATCH (n) WITH n.community_multilevel AS c, toString(n.<id_column>) AS id, n.degree AS d ORDER BY d DESC
WITH c, head(collect(id)) AS top, max(d) AS top_degree, collect(d) AS ds, count(*) AS size
RETURN c, size, top, top_degree, size([x IN ds WHERE x = top_degree]) AS tied
  ORDER BY size DESC LIMIT 5
```

Keep `count(*) AS size` and `ORDER BY size DESC`: sorting by degree picks the wrong clusters. `tied`
above 1 means that many members share the top value: say so. To rank a column instead of degree, use
it as `d`, converting a number stored as text with
`toFloat(CASE WHEN n.<column> =~ '[-+]?([0-9]+([.][0-9]*)?|[.][0-9]+)([eE][-+]?[0-9]+)?' THEN n.<column> END)`,
which turns blanks and words into null, and take
`head(collect(CASE WHEN d IS NOT NULL THEN id END)) AS top`. To rank one node kind, put the kind test
in `d`, `CASE WHEN n.<kind_column> = '<kind>' THEN n.<column> END AS d`, so other kinds become null
and `top` skips them. A null `top` means no member of the group has a value that reads as a number,
or none is of that kind: check the raw values before saying the group has none. A value with spaces
around it (`' 70'`) does not convert; if the raw values show any, say those were not ranked. Do not
filter with `WHERE` before the grouping, which shrinks `size`. Read this query; do not color it.

For N communities use `LIMIT N`. When the request covers more communities than a limit can name,
such as every community or all above a size, end the query in one row instead of the `RETURN`, since
a reply shows at most 20 rows and another run renumbers the communities:

```cypher
WITH c, size, top, top_degree, size([x IN ds WHERE x = top_degree]) AS tied ORDER BY size DESC
RETURN count(*) AS communities, collect(size) AS sizes, collect(top) AS tops, collect(tied) AS tieds
```

Add `WHERE size >= <n>` after `AS tied` for all above a size. If a reply still shows only 20 rows,
answer from those and the reply's count, say which you did not answer, and do not run it again.

Pass `output_type: "nodes"` to read rows; the default `shape` returns counts only. A result shows at
most 20 rows, and a `LIMIT` also caps the reported count, so count values with `count(DISTINCT ...)`
before listing them; a cut list cannot prove a value is absent. Return named properties
(`RETURN n.<id_column> AS id`) rather than whole nodes, which return every column.

## Supported Cypher

| Supported | Not supported, and what to write instead |
|---|---|
| `MATCH`, `WHERE`, `RETURN`, `WITH`, `ORDER BY`, `SKIP`, `LIMIT`, `DISTINCT` | writes: `CREATE`, `DELETE`, `SET`, `MERGE` |
| `count`, `sum`, `avg`, `min`, `max`, `collect` | `ORDER BY` a column you did not return: return it, then order by its alias |
| two node-only patterns in one `MATCH (a), (b)` | a second `MATCH` that shares no alias with the first: write one `MATCH (a), (b)`, with no relationship in it |
| `OPTIONAL MATCH`, `UNWIND`, `UNION` (partial), `IN [...]`, `IS NULL`, `CONTAINS`, `STARTS WITH`, `=~`, `toLower()` | `toLower()` in a query with a relationship: match the exact stored value |
| a column name containing `.` or `-`, in backticks: ``n.`user.name` `` | |
| `CALL graphistry.degree()`, `CALL graphistry.igraph.<algorithm>()` | `graphistry.nx.*` procedures are refused; use `graphistry.igraph.*` |
| a label `(n:Hashtag)`, matched against the `type` column | a label with no `type` column fails with `column-not-found` `label__Hashtag` |
| a relationship type `[e:MENTIONS]`, matched against the edge `type` column | a relationship type with no edge `type` column fails with `column-not-found` |
| an edge's properties: `RETURN a.<id_column> AS src, b.<id_column> AS dst, e.rel AS rel` | in `query_graph`, `RETURN e` returns the edge's attributes without its endpoints; in `create_collection` it colors the connections (Coloring) |

`community_multilevel` needs `{directed: false}`, and every run can relabel the communities and move
nodes between them, so compute and filter in one query, color the ids that query returned, and never
reuse a community id from an earlier query; the server refuses a filter on a literal community id.
The `degree`, `degree_in`, and `degree_out` columns `get_session_info` lists exist only for
rendering and fail in a query; use `CALL graphistry.degree()`. Run a `graphistry.igraph.*` call
before judging it: only when it fails with `Vertex attribute conflict` (older servers, on a graph
with a `name` node column) report that the algorithm cannot run, without retrying.

## Coloring

Call `create_collection` only when the request asks to color, highlight, or select part of the graph
(nodes or connections), or to show it on the graph. A question only reads, including "show me" a
list or an answer.

`create_collection` takes Cypher that returns one node alias whole, the relationship `e` of one
directed hop whole, or node ids. Other projections, aggregates, `UNION`, and longer patterns are
refused as a collection, and the refusal names the supported shapes; rewrite to one of them rather
than reporting failure. Adding `DISTINCT` to a returned endpoint is the repair only for one
directed relationship.

- the matched nodes: `MATCH (n) WHERE n.score > 10 RETURN n`
- one endpoint of one directed relationship: `MATCH (a)-[e]->(b) WHERE e.rel = 'mentions' RETURN DISTINCT b`
- the connections themselves, when the request asks for connections, or the filtered value lives in
  an edge column and the request names no node kind:
  `MATCH (a)-[e]->(b) WHERE e.rel = 'mentions' RETURN e`. When connections are defined only by their
  endpoints' kinds ("from accounts to hashtags"), filter `a` and `b` and add no edge-value filter,
  which silently drops edges of other types.
  - `ORDER BY`, `LIMIT`, and projections are refused.
  - In `WHERE`, use plain comparisons joined by `AND`, without parentheses. `OR`, `NOT`,
    `toLower()`, arithmetic, and a filter after `WITH` are refused; `IN [...]` works only as the
    only condition.
  - For several values plus another condition, make one collection per value; for both directions
    around a node, one `->` and one `<-` collection.
- node ids, including after a `CALL`: a column named `nodeId` or `<id_column>`, or `collect()` lists
  with one list per row. The server runs the query once more and colors every id it returns, not
  only the 20 rows `query_graph` shows, up to 50,000. Return the ids as stored, `nodeId` or
  `n.<id_column>`, never `toString()` of them: the server matches them against the id column as
  stored, so a number id turned into text matches nothing, and it refuses a query whose ids match no
  node. Filtering with `toString()` is fine; only the returned ids must be as stored.

A node and its neighbors, a top N, and a community are id queries: validate the query with
`query_graph`, then pass the same query to `create_collection`.

```cypher
MATCH (a)-[]->(b) WHERE a.<id_column> = 'x' RETURN collect(DISTINCT b.<id_column>) AS ids
MATCH (b)-[]->(a) WHERE a.<id_column> = 'x' RETURN collect(DISTINCT b.<id_column>) AS ids
CALL graphistry.igraph.pagerank() YIELD nodeId, pagerank
  WITH nodeId, pagerank ORDER BY pagerank DESC LIMIT <N> RETURN collect(nodeId) AS ids
CALL graphistry.igraph.community_multilevel({directed: false}) YIELD nodeId, community_multilevel
  WITH community_multilevel AS c, collect(nodeId) AS ids, count(*) AS size
  ORDER BY size DESC LIMIT 3 RETURN size, ids
CALL graphistry.igraph.community_multilevel({directed: false}) YIELD nodeId, community_multilevel
  WITH community_multilevel AS c, collect(nodeId) AS ids WHERE 'x' IN ids RETURN size(ids) AS size, ids
CALL graphistry.degree() YIELD nodeId, degree WITH nodeId, degree WHERE toString(nodeId) IN ['a', 'b']
  WITH degree, collect(nodeId) AS ids ORDER BY degree DESC LIMIT 3 RETURN degree, ids
```

The first two collect a node's out- and in-neighbors; color them with the node itself,
`MATCH (n) WHERE n.<id_column> = 'x' RETURN n`. The fourth returns the three largest communities,
so a tie for the largest shows, and the last groups an id list by degree, with every node tied at
a degree in one row: read those two, since some servers refuse a result with several rows of ids.
To color the largest community, color the same query with `LIMIT 1` once the sizes show no tie,
or the community containing one of its members. The fifth finds the community containing node
`x`: write `x` as stored, quoted for a text id and bare for a number, since `'42' IN ids` never
matches the number 42. To read ids rather than color them, the same queries may collect
`toString()` of them.

On a server whose `create_collection` does not take node ids (its description does not mention
them, or it refuses `CALL`), color an id list instead: collect `toString()` ids with `query_graph`,
then color `MATCH (n) WHERE toString(n.<id_column>) IN ['x', 'a', 'b'] RETURN n`.

A query is limited to 64 KB. If an `IN` list would pass about 60,000 characters, split it; for a
node's neighbors, color `MATCH (a)-[e]->(b) WHERE a.<id_column> = 'x' RETURN DISTINCT b`, its `<-`
form, and the node itself, `MATCH (n) WHERE n.<id_column> = 'x' RETURN n`, instead. A session keeps
at most 10 collections, so for a list too long for a few parts, report its size instead of coloring
it.

A request colored as several collections (both directions, one per value, a split list) takes one
`create_collection` call per part: give the parts distinct names and the same color, make every
call, and report the distinct total from the id lists (their union): parts can overlap, so their
counts do not add up. With no id list, report each part's count and say the parts can overlap. For
ids, the match count should equal the number of ids; when the reply says fewer ids name a node,
re-check how the query returns them.

## Workflow

1. Use the `session_id` you were given. When the user says the graph is open in their browser, act
   on that session: ask for its `session_id`, or call `list_sessions`. With only a dataset id and no
   open graph, call `create_session`; do not pick an unknown id from `list_sessions`, which also
   lists sessions you created. Before changing a session taken from `list_sessions`, check that the
   `Dataset:` line of its `get_session_info` matches the dataset the user named, ignoring hyphens;
   if you do not know that dataset, the line does not match, or more than one session fits, ask the
   user which one.
2. `get_session_info` for the schema; choose columns only from it. A line ending
   `(+K more not listed)` is truncated, so a missing column is not evidence it does not exist: ask
   rather than invent a name. `unavailable (schema could not be read)` is a failed inspection. It
   lists columns, not stored values, so it never proves a value is absent.
3. **Inspect stored values before filtering on them.** Natural-language nouns from the user are
   unobserved candidates, never literals. Count the distinct values of the relevant column with
   `count(DISTINCT ...)`, then return them, and match them exactly. Look up a named node or word
   directly, since a top-20 list hides the rest. Only in a node-only query, `MATCH (n)`, compare
   `toLower()` on both sides; for free text use `toLower(n.<column>) CONTAINS toLower('<word>')`,
   which matches inside longer words (`cat` in `catalog`) and misses irregular forms (`city`,
   `cities`), so check the matches. When a word can mean more than one stored set, say which one you
   counted.
4. **Filter on every node kind the request names**, in every query, rankings included: "top 10
   accounts by followers" needs the kind filter, because other kinds can carry the same column.
   After a `CALL`, which no `MATCH` can follow, collect the kind's ids first, `MATCH (n) WHERE
   n.<kind_column> = '<kind>' RETURN collect(toString(n.<id_column>)) AS ids`, then rank them with
   `WHERE toString(nodeId) IN [...]`, returning `nodeId` as stored when you will color the ranking.
   Inside a community ranking, put the kind test in `d` instead (Query in Cypher), so community sizes stay
   whole.
   When the request names the kind of the result ("the hashtags X
   links to"), color those nodes, `RETURN DISTINCT b` with a kind filter on `b`, not the
   connections.
5. Validate with `query_graph` the exact Cypher query you will pass to `create_collection`. Fix
   what any error names and call again.
6. When the request asks to change the view (Coloring), `create_collection` with that exact
   validated query, and report the match count it returns.
   When the request asks who, which, or for a top N, also name the items, from the validated
   query's result or from the ids the `create_collection` reply lists.
   When the preflight cannot produce a count, the collection is still applied and the reply says
   so: report "applied, count unavailable" rather than inventing a number.

A failed query is not an inspection result. Zero rows never establishes absence when any value in
the query came from the user's wording rather than from a tool result. Confirm every value was
tool-observed before reporting an empty result.

"External/public" and "internal/private" IP are derived properties, not columns; classify the
stored IP values with `references/ip-classification.md`.

## Decision Rules

- Use this skill when the graph is already open, or to open one with `create_session`, and the task
  is to query or recolor it, or when the user wants a graph of rows you already have and the server
  lists `create_graph`.
- Route to `pygraphistry-gfql` for GFQL written as Python AST objects (`n()`, `e_forward()`) or
  for `g.gfql()` in a notebook. This skill covers the MCP tools only.
- Route to `pygraphistry`, or the separate PyGraphistry MCP (`github.com/graphistry/graphistry-mcp`),
  to build a graph in Python, or for a file you cannot read or data too large for one
  `create_graph` call.
- Route to `graphistry-rest-api` for auth, upload, and dataset endpoints.

## Safety Rules

- Keep credentials in environment variables. Never hardcode a username, password, personal key, or
  JWT.
- Send the credential in the `Authorization` header. Never put one in a URL query parameter. No
  documented tool parameter takes a credential, so it stays out of the model's context — never
  add one to `arguments` yourself.
- Treat mutation tools as user-visible: only create, update, or delete a collection when the user
  asked to change the visualization.

## References

- `references/connection.md`: credentials, transport session, session ownership, status codes.
- `references/ip-classification.md`: external/internal IP rules.
- Graphistry Hub docs: https://hub.graphistry.com/docs/
- MCP specification: https://modelcontextprotocol.io/specification/
- REST auth docs: https://hub.graphistry.com/docs/api/1/rest/auth/
