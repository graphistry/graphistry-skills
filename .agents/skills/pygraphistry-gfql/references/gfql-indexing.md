# GFQL indexes and explain

Verified against PyGraphistry 0.63.2.
The decision rules live in `SKILL.md`; this file holds the public lifecycle, index kinds,
planner controls, DDL/wire forms, explain fields, and current limits.

## Public Python lifecycle

Index builders are functional: each returns a new `Plottable` and leaves its input unchanged.
This complete ring graph is small enough to run locally and exercises the index path:

```python
import polars as pl
import graphistry

nodes = pl.DataFrame({
    "id": list(range(60)),
    "email": [f"u{i}@example.test" for i in range(60)],
})
edges = pl.DataFrame({
    "src": list(range(59)) + [59],
    "dst": list(range(1, 60)) + [0],
    "type": ["T"] * 60,
    "txn_id": list(range(60)),
})
g = graphistry.edges(edges, "src", "dst").nodes(nodes, "id")

gi = (
    g.gfql_index_all(engine="polars")
     .gfql_index_node_props(["email"], engine="polars")
     .gfql_index_edges(
         "both", engine="polars", type_column="type", type_values=["T"]
     )
)
print(
    gi.show_indexes(engine="polars")[
        ["name", "kind", "engine", "valid", "query_engine", "usable", "reason", "nbytes"]
    ]
)

query = "MATCH (m {id: 0})-[e]->(p) RETURN p.id AS pid"
report = gi.gfql_explain(query, engine="polars")
assert report["error"] is None and report["used_index"] is True
assert report["decision_code"] == "index_selected"

off = gi.gfql_explain(query, engine="polars", index_policy="off")
assert off["error"] is None and off["used_index"] is False
assert off["decision_code"] == "policy_off"

result = gi.gfql(query, engine="polars")
assert isinstance(result._nodes, pl.DataFrame)
```

| API | What it does |
| --- | --- |
| `g.gfql_index_all(col_stats_by_type=False, engine='auto')` | Builds both edge adjacencies, `node_id` when ids are unique, and supporting planner facts/sidecars (column stats, low-cardinality categories, endpoint rows, temporal-text flags). It does **not** build property or typed indexes. |
| `g.gfql_index_edges(direction='both', engine='auto', *, type_column=None, type_values=None)` | Builds outgoing/incoming adjacency (`'forward'`, `'reverse'`, or `'both'`); with `type_column` and `type_values`, also builds typed edge sidecars. |
| `g.gfql_index_node_props(columns, engine='auto')` | Builds `node_prop` indexes for the listed columns and skips unindexable dtypes. |
| `g.gfql_index_node_types(engine='auto', *, type_column=None, type_values=None)` | Builds node type/label row-position segments (`node_type_segment`). A scalar column partitions rows; a Boolean `label__<Label>` column records membership. |
| `g.create_index(kind, *, column=None, name=None, engine='auto')` | Builds one core index: `edge_out_adj`, `edge_in_adj`, `node_id`, `node_prop`, or `edge_prop`. Raises when the requested column or uniqueness contract cannot be met. |
| `g.drop_index(kind=None, *, column=None, value=None)` | Drops one index or all indexes; idempotent. For `node_type_segment`, pass `column` and optionally `value`. |
| `g.gfql_index_col_stats(node_columns=None, edge_columns=None, node_type_column=None, edge_type_column=None, col_stats_by_type=False, engine='auto')` | Optional integer column-stat facts used by some count shortcuts; `gfql_index_all()` builds the default ones. |
| `g.show_indexes(engine='auto')` | Returns a pandas DataFrame describing resident indexes and sidecars: `name`, `kind`, `key_col`, `engine`, `backend`, `n_keys`, `n_rows`, `nbytes`, `valid`, `query_engine`, `usable`, `reason`. |
| `g.gfql_explain(query, *, index_policy='use', engine='auto', include_engine_plans=False)` | Executes the query locally under a trace and reports index/route decisions plus optional Polars plans and collect timings. |

Module-level helpers live in `graphistry.compute.gfql.index`: `create_index`, `drop_index`,
`show_indexes`, `gfql_index_all`, `gfql_index_edges`, `gfql_index_node_props`,
`gfql_index_node_types`, `gfql_index_col_stats`, `with_index_policy`, `index_trace`,
`set_cost_gate_frac`, and `reset_cost_gate_frac`. The `Plottable` methods are the preferred
high-level API.

## Core index kinds

| Kind | Lookup it accelerates | Notes |
| --- | --- | --- |
| `edge_out_adj` | Forward hops from known source ids | CSR over the edge source column. |
| `edge_in_adj` | Reverse hops from known destination ids | Undirected traversal needs both directions. |
| `node_id` | Start/result node lookup by the bound node id | Requires unique node ids. `gfql_index_all()` skips it on duplicates; explicit `create_index('node_id')` raises. |
| `node_prop` | Start nodes found by a non-id node column (for example email) | Supports string, integer, categorical, timestamp, float, and Boolean columns. Nulls and float NaNs are excluded. |
| `edge_prop` | Edges found by an edge property (for example transaction id) | Same supported dtypes; duplicate lookups retain every matching row. |

`gfql_index_edges(..., type_column=..., type_values=...)` adds typed edge sidecars, and
`gfql_index_node_types(...)` adds node type/label segments. They are explicit setup costs:
`gfql_index_all()` does not build them. Typed sidecars appear as `typed:*` or
`node_type_segment` rows in `show_indexes()`.

## Query shapes that can use an index

With a resident, usable index, these forms can take the index path:

- Cypher queries that start from known nodes: `MATCH (m {id: $x})-[e]->(p)`,
  `WHERE m.id = $x`, and `WHERE m.id IN [...]`, over one or more hops, returning nodes,
  properties, or several aliases.
- The same queries in `GRAPH { ... }` form.
- Native chains such as `[n({'id': is_in([...])}), e_forward(), n()]`.
- Start nodes found through a `node_prop` index, or edges found through an `edge_prop` index.
- Direct `g.hop(nodes=..., hops=..., direction=...)` calls.
- Cross-alias `OR` queries whose branches have indexed node predicates.

Unseeded scans, a seed list containing `null`, `IN` inside `OR`/`NOT`, unsupported
predicates or dtypes, a missing/stale/engine-mismatched index, a dense frontier rejected by
the cost gate, and `index_policy='off'` do not take that index path; the planner may still
use another usable index/fast path or scan. `gfql_explain()` is the authoritative check for
a specific query and engine.

## Planner controls

`g.gfql(..., index_policy=...)` is a per-call choice:

| Policy | Behavior |
| --- | --- |
| `'use'` (default) | Use a resident, cost-gated index when it covers the query. Never builds one. |
| `'auto'` | Build an adjacency index during the query when the planner predicts the selective seed set will pay off; otherwise scan. |
| `'force'` | Build missing indexes and bypass the cost gate for an index-coverable query. It does **not** force an un-coverable shape onto the index; that still scans and reports `not_index_coverable`. |
| `'off'` | Disable index paths. It does **not** disable every GFQL/Polars non-index fast path; inspect `report['steps']` and the actual result frame type. |

When using `index_policy='off'` as an index baseline, check `report['error'] is None`
before inferring that `not report['used_index']` means no work ran. `used_index` only
reports non-fast-path index steps; a Polars fast path may still have served the query.
Inspect `steps` (`op`, `served`, `seam`/`operation`) and verify
`isinstance(result._nodes, pl.DataFrame)` when engine matters. For route-vs-general parity
of GFQL's non-index fast paths, upstream 0.63.2 provides `bin/test-routes-off.sh`
(`GFQL_ROUTES_OFF`), which is stronger than `index_policy='off'`.

Adjacency cost-gate defaults are `0.5` for pandas and `0.02` for `polars`, `cudf`, and
`polars-gpu` (fraction of distinct source keys). Property-index lookups use `0.02` by
default. Broad filters or dense property candidates can intentionally trigger `scan_cost`;
do not blindly use `force`. Override per process with `set_cost_gate_frac(engine, frac)` or
the `GFQL_INDEX_COST_GATE_FRAC` / per-engine env vars; `reset_cost_gate_frac()` restores the
defaults. `with_index_policy(g, policy)` returns a copy carrying a graph-level policy.

Indexes are engine-specific. Build for the engine that will serve the query and verify
`show_indexes(engine=...)['usable']` and `reason`. Rebinding a replacement `.edges(...)` or
`.nodes(...)` frame invalidates affected indexes through object identity + a structural
fingerprint; binding is treated as immutable. The fingerprint is `(n_rows, columns, engine)`
and is value/dtype-blind, so an in-place edit can leave `valid=True` with stale contents.
After an in-place edit, recover with `g = g.drop_index().gfql_index_all()` and re-add
optional property or typed indexes.

Do not make a blanket result-parity promise: 0.63.2 has known exceptions (below), even though
indexes are intended as accelerators. Compare against the same query with
`index_policy='off'` when the shape or edge-id binding is one of those cases.

## DDL and wire forms

`g.gfql(...)` recognizes GFQL index DDL before ordinary Cypher:

```python
result = g.gfql(
    "CREATE GFQL INDEX FOR edge_out_adj; "
    "CREATE GFQL INDEX FOR node_id; "
    "MATCH (m {id: 0})-[e]->(p) RETURN p.id AS pid"
)
```

DDL forms are `CREATE GFQL INDEX [name] [IF NOT EXISTS] FOR <kind> [ON (col)]`,
`DROP GFQL INDEX ...`, and `SHOW GFQL INDEXES`. Leading DDL statements can be stacked with
`;` before a query; `SHOW GFQL INDEXES` returns a table and cannot be combined with other
statements. A stacked DDL+query call returns the final query result, not the indexed graph;
use separate `g.gfql('CREATE ...')` calls when you want to keep an indexed graph for later
queries. Property-index DDL accepts a column (`ON (email)`); `CREATE GFQL INDEX` also accepts
an index name, while `CALL graphistry.create_index.write` accepts `name` and `engine`.
Index DDL has no `ENGINE` clause; select the build engine with `g.gfql(..., engine=...)` or
use the `gfql_index_*`/`create_index` methods.

Standalone `CALL` index ops (the same calls can index an intermediate graph inside a
`GRAPH { USE ... CALL ... }` binding):

```python
g_eprop = g.gfql("CREATE GFQL INDEX FOR edge_prop ON (txn_id)")
g_built = g_eprop.gfql("CALL graphistry.create_index.write({kind: 'edge_out_adj'})")
g_dropped = g_built.gfql("CALL graphistry.drop_index.write({kind: 'edge_out_adj'})")
```

Native `let()` bindings accept wire ops; on explicit Polars, use `let()` rather than a flat
chain with a leading wire op (see limits):

```python
from graphistry import n, e_forward, is_in, let, ref
from graphistry.compute.gfql.index.wire import CreateIndex

query = let({
    "indexed": [CreateIndex("edge_out_adj")],
    "out": ref("indexed", [n({"id": is_in([0, 3])}), e_forward(), n()]),
})
out = g.gfql(query, engine="polars")
```

The JSON wire protocol has `CreateIndex`, `DropIndex`, and `ShowIndexes` program types;
`index_policy` rides in the request envelope alongside `engine`. A `gfql_remote` call can
therefore include index operations and an index policy. `gfql_explain()` itself is local
only and is not returned by remote graph or shape calls.

Narrowing a graph (including a `GRAPH` pipeline stage) produces new frames, so indexes on
the input do not carry to the narrowed graph. Build indexes after narrowing with
`CALL graphistry.create_index.write` inside a `GRAPH` binding or `CreateIndex` in a `let()`
binding. Each pipeline invocation rebuilds its intermediate indexes; measure the full
pipeline before claiming a speedup.

## Explain report and Polars plans

```python
report = gi.gfql_explain(
    "MATCH (m {id: 0})-[e {type: 'T'}]->(p)-[f]->(r) RETURN r.id AS rid",
    engine="polars",
    include_engine_plans=True,
)
assert report["error"] is None
assert report["used_index"] is True
for entry in report["engine_plans"]:
    print(entry["op"], entry["engine"], entry["output_shape"], entry["elapsed_ms"])
```

`gfql_explain()` **executes** the query (like SQL `EXPLAIN ANALYZE`), catches query
exceptions into `report['error']`, and does not raise them. `g.gfql_validate(...)` is the
zero-execution preflight; `g.gfql(..., validate=True)` validates and then executes the
query. All the examples above require a suitable graph and resident index; do not assert
`used_index` on a bare or unindexed graph.

Always-present fields: `engine`, `index_policy`, `resident_indexes`, `steps`, `used_index`,
`est_seed_cardinality`, `est_result_rows`, `chosen_direction`, `decision_reason`,
`decision_code`, and `error`. Check `error` first: preflight errors such as an invalid
`index_policy` raise before the trace, while failures inside `g.gfql()` (including malformed
Cypher and a missing parameter) are captured. An error report's `used_index` may already be
true if an index step ran before failure. `used_index` is true only when a non-fast-path
trace step took an index path; inspect `steps` for the exact step and decline reasons.
Fast-path entries (`op: fast_path`) are recorded in `steps` but excluded from `used_index`.
In a multi-stage pipeline, `used_index` is true when any stage used an index.

Stable `decision_code` values and what they mean:

- `index_selected` — a coverable index step served the query.
- `policy_off` — `index_policy='off'` disabled index paths (the report still sets this even
  if no non-fast-path step ran).
- `no_resident_index` — under `policy='use'`, the registry is empty for the request; build a
  suitable index with `gfql_index_all` or a targeted builder when a coverable route is wanted.
- `not_index_coverable` — the query shape cannot take an index path even with `force`.
- `scan_cost` — an index exists but a cost gate declined it (large adjacency frontier or
  property-candidate gather cost); rebuilding does not change the cost decision.
- `index_path_unavailable` — the requested index path could not serve; read
  `decision_reason` and `steps`. A semantic decline (for example empty property candidates
  would change canonical scalar filtering) or a cost decline is not fixed by rebuilding;
  rebuild only when `steps`/`reason` show a missing, stale, or mismatched index.
- `engine_mismatch` — the index was built for a different engine; rebuild for the query
  engine.
- `missing_graph_columns`, `index_build_declined`, and the `col_stats_*` outcomes — inspect
  the graph bindings, index support, and column-stat reason.

`decision_code` can be `None` when no non-fast-path traced decision was recorded (for
example a query served only by fast paths or with no index-trace steps). `index_policy='off'`
still reports `policy_off`. Do not infer a decision from absence; check `error` and `steps`.

With `include_engine_plans=True`, local `polars` and `polars-gpu` reports add:

- `engine_plans`: entries with `op` (`collect` or `collect_all`), `engine`,
  `output_shape`, `elapsed_ms`, and `plan`.
- `total_ms`: wall time including planning and tracing.
- `collect_ms`: sum of the timed GFQL collections.

Omit the flag and those three keys are omitted. On pandas/cuDF the list is empty; an
index-served eager Polars query can also have no collect entries. `report['engine']` is
resolved before the query and does not prove which engine executed if `auto` falls back;
verify the actual result frame type (`isinstance(result._nodes, pl.DataFrame)`) as well.
A `polars-gpu` label in a plan entry identifies the requested collection mode and is not
proof that every operator executed on device; require `cudf_polars` execution evidence plus
timing/memory. Plan text may contain paths or filter values; review it before sharing.

## Current limitations and gaps

- `gfql_index_all()` builds supporting sidecars in addition to the structural indexes;
  categories, endpoint rows, and typed/type segments can scale with rows. `show_indexes()`
  reports a per-row `nbytes` signal; `show_indexes(...)['nbytes'].sum()` is a coarse resident
  footprint, not a process RSS measurement. Prefer targeted builders when memory is
  constrained.
- Explicit `engine='polars'` index builds require eager Polars frames. A `LazyFrame` raises
  `GfqlIndexNotImplementedError`; collect and rebind for a native Polars index, or let
  `engine='auto'` materialize a pandas index (and labels) instead.
- In 0.63.2 source behavior, `show_indexes(engine='polars-gpu')` marks a Polars-built index
  `usable=False` with an engine-mismatch reason. Build for the exact query engine or trust
  `usable`/`reason`; one unusable index does not force the whole query to scan.
- On explicit `engine='polars'`, a flat native chain beginning with `CreateIndex` or
  `call('create_index', ...)` before traversal raises `NotImplementedError` (`call() before a
  traversal`). Build indexes with the Plottable builders or `CREATE GFQL INDEX` DDL first, or
  wrap the wire op in a `let()` binding; `engine='auto'` instead falls back to pandas for that
  flat chain.
- `index_policy='force'` only bypasses the cost gate for coverable queries; it is not a
  blanket result-parity guarantee. `index_policy='off'` disables index paths only and is not
  equivalent to upstream `GFQL_ROUTES_OFF` (`bin/test-routes-off.sh`).
- `gfql_index_all()` does not build `node_prop`, `edge_prop`, typed edge sidecars, or
  `node_type_segment`; those remain explicit setup calls.
- Known 0.63.2 correctness caveats:
  - **Undirected `to_fixed_point` wave-front:** the indexed and scan node sets can diverge;
    upstream `graphistry/tests/compute/gfql/index/test_index.py` carries a strict xfail
    documenting an indexed-vs-scan node-set divergence with identical edges. Compare the same
    query with `index_policy='off'` before trusting parity.
  - **Repeated bound edge ids:** when the column bound with `bind(edge=...)` holds one id on
    several rows, `hop()`/`chain()` can return edges on no matching path; building an index
    can change the result (CHANGELOG 0.63.0, issues #2950/#3207). Use unique edge ids or
    leave the edge id unbound. For pandas/cuDF frames with repeated index labels and no edge
    id binding, reset the index (`edges.reset_index(drop=True)`) or bind a unique edge id
    before querying.
- `set_call_mode()`, `set_cost_gate_frac()`, and the streaming setters are process-global;
  scope and restore them when a single step needs a different policy.

## Source anchors

- `graphistry/compute/ComputeMixin.py` — public index and `gfql_explain()` methods.
- `graphistry/compute/gfql/index/api.py` — lifecycle builders, planner gates, `show_indexes()`.
- `graphistry/compute/gfql/index/cost.py` and `policy.py` — cost gates and policy validation.
- `graphistry/compute/gfql/index/explain.py` — explain report and Polars plan trace.
- `graphistry/compute/gfql/index/cypher_ddl.py` and `wire.py` — DDL, native ops, JSON wire forms.
- `docs/source/gfql/indexing.rst` — canonical indexing guide and `gfql_explain` examples.
