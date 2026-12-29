---
name: pygraphistry-gfql
description: >
  Construct and run GFQL graph queries in PyGraphistry using chain-list syntax or Cypher strings.
  Use when asked to "query my graph with GFQL", "MATCH pattern in graphistry", "find paths between nodes",
  "hop constraints", "let bindings", "GRAPH constructor", or "run Cypher on my graph".
  Also triggers on "g.gfql()", "n() e_forward() n()", "chain-list query", "subgraph extraction",
  "remote graph query", "GFQL index", "index lifecycle", "rebind invalid index", "seeded lookup",
  "gfql_explain", "explain trace", "pattern matching in graphistry", "schema strictness",
  "strict schema validation", "call mode", "GFQL_POLARS_CALL_MODE", "Polars engine fallback", or
  version-sensitive 0.63.2 GFQL APIs. Proactively suggest when the user wants multi-hop traversal,
  pattern matching, accelerated seeded lookups, explain traces/index rebuilds, or strict
  schema/call-mode behavior on a graph already loaded in PyGraphistry.
---

# PyGraphistry GFQL

## Doc routing (local + canonical)
- First route with `../pygraphistry/references/pygraphistry-readthedocs-toc.md`.
- Use `../pygraphistry/references/pygraphistry-readthedocs-top-level.tsv` for section-level shortcuts.
- Only scan `../pygraphistry/references/pygraphistry-readthedocs-sitemap.xml` when a needed page is missing.
- Use one batched discovery read before deep-page reads; avoid `cat *` and serial micro-reads.
- In user-facing answers, prefer canonical `https://pygraphistry.readthedocs.io/en/latest/...` links.

## Index and explain diagnostics (verify exact keys/codes in `references/gfql-indexing.md`)

Before asserting any explain field, confirm the exact key names and stable `decision_code` values in
`references/gfql-indexing.md` (report is a plain dict: `engine`, `index_policy`, `resident_indexes`,
`steps`, `used_index`, `decision_code`, `decision_reason`, `error`; use bracket access, not
attribute access). For version-sensitive 0.63.2 index/explain questions, read that reference first.

| Report signal | Meaning | What to do |
| --- | --- | --- |
| `used_index` true, `decision_code` `index_selected` | a coverable route took a resident index | good; check `steps` for which step used it |
| `used_index` false, `decision_code` `policy_off` | `index_policy='off'` scan baseline | expected baseline; check `error` is None first |
| `used_index` false, `decision_code` `not_index_coverable` | query shape cannot be served by an index, even with `force` | keep the scan; `force` does not invent coverage |
| `used_index` false, `decision_code` `scan_cost` | an index exists but a cost gate declined it (large adjacency frontier, or property-candidate gather cost) | do **not** rebuild — it is a cost decision; change selectivity or the cost-gate setting deliberately |
| `used_index` false, `decision_code` `no_resident_index` | no index is resident for the request under `policy=use` | build indexes for the query engine (`gfql_index_all`) when a coverable route is wanted |
| `used_index` false, `decision_code` `index_path_unavailable` | the requested index path could not serve; read `decision_reason` and `steps` | rebuild only if they show a missing/stale/mismatched index; a semantic decline (e.g. empty property candidates would change canonical scalar filtering) or a cost decline is not fixed by rebuilding |
| `used_index` false, `decision_code` `engine_mismatch` | index built for a different engine | rebuild for the engine the query uses |
| `decision_code` `index_build_declined` | no index could be built for this query | inspect column/type support in `show_indexes` before retrying |
| `decision_code` is None | no traced decision was recorded (for example no index-trace steps); `index_policy='off'` still reports `policy_off` | do not infer a decision from absence; check `error` and `steps` |
| `error` is not None | query failure captured by `gfql_explain` (it does not raise) | fix the query; `used_index` and `steps` reflect what was collected before the failure (an index step may already have run, so `used_index` can be true) |

Check `report['error']` first in every case: preflight errors such as an invalid `index_policy` value
raise before the trace instead of returning a report, while failures inside `g.gfql()` — including
malformed Cypher and a missing Cypher parameter — are captured in `report['error']`. A report without
a traced decision leaves `decision_code` None.

Minimal uncovered-traversal example — a variable-length query is not index-coverable, so `force` still scans:

```python
report = g.gfql_explain(
    "MATCH (a {id: 7})-[*1..3]->(b) RETURN b.id AS bid",
    engine='polars',
    index_policy='force',
)
assert report['error'] is None
assert report['used_index'] is False
assert report['decision_code'] == 'not_index_coverable'
```

## Two syntaxes, one entrypoint

`g.gfql()` accepts **both** chain-list (Python AST objects) **and** Cypher strings. It auto-detects the language from the argument type:

```python
# Chain-list syntax (Python AST objects)
g2 = g.gfql([n({'type': 'person'}), e_forward(), n()])

# Cypher string syntax (auto-detected)
g2 = g.gfql("MATCH (p:Person)-[r:KNOWS]->(q:Person) RETURN p.name, q.name")

# Explicit language parameter (optional)
g2 = g.gfql(query_string, language="cypher")
```

**When to use which:**
- **Chain-list**: Programmatic composition, dynamic parameterization, when building queries from code
- **Cypher**: Readability, familiarity for Cypher users, complex pattern matching with RETURN/ORDER BY/LIMIT

## Quick start — chain-list
```python
from graphistry import n, e_forward

g2 = g.gfql([
    n({'type': 'person'}),
    e_forward({'relation': 'transfers_to'}, min_hops=1, max_hops=3),
    n({'risk': True})
])
```

## Quick start — Cypher
```python
# Simple pattern match
g2 = g.gfql("MATCH (p:Person)-[r:KNOWS]->(q:Person) WHERE p.age > 30 RETURN p.name, q.name")

# Variable-length paths
g2 = g.gfql("MATCH (a:Account)-[*1..3]->(m:Merchant) RETURN a, m")

# Parameterized queries
g2 = g.gfql(
    "MATCH (n) WHERE n.score > $cutoff RETURN n.id, n.score ORDER BY n.score DESC LIMIT $top_n",
    params={"cutoff": 50, "top_n": 10}
)

# Relationship type alternation
g2 = g.gfql("MATCH (a:Person)-[:KNOWS|COLLABORATES_WITH]->(b:Person) RETURN a.name, b.name")
```

See `references/gfql-cypher.md` for the full clause/function inventory and label-column mapping.

## GRAPH constructor and Let/DAG bindings

```python
from graphistry import n, e_forward, let, ref

# Subgraph as a graph object (not a table)
subgraph = g.gfql("GRAPH { MATCH (a)-[r]->(b) WHERE a.risk_score > 7 }")

# Named bindings forming a DAG; ref() operates on the referenced binding's output
result = g.gfql(let({
    'high_risk': n({'risk_score': {'$gt': 0.8}}),
    'neighborhoods': ref('high_risk', [e_forward(max_hops=2), n()])
}), output='neighborhoods')
```

Independent bindings operate on the root graph. See `references/gfql-cypher.md` for multi-stage DAGs,
nested `let` scope rules, and the GRAPH/USE pipeline form.

## Targeted patterns (high signal)
```python
# Edge query filtering
g2 = g.gfql([n(), e_forward(edge_query="type == 'replied_to' and submolt == 'X'"), n()])
```

```python
# Same-path constraints with where + compare/col
from graphistry import col, compare
g2 = g.gfql([n(name='a'), e_forward(name='e'), n(name='b')], where=[compare(col('a', 'owner_id'), '==', col('b', 'owner_id'))])
```

```python
# Traverse 2-4 hops but only return hops 3-4
g2 = g.gfql([e_forward(min_hops=2, max_hops=4, output_min_hops=3, output_max_hops=4)])
```

## Edge direction variants
- `e_forward()` — source-to-destination
- `e_reverse()` — destination-to-source
- `e_undirected()` — both directions
- `e()` — alias for any direction

## High-value patterns
- `g.gfql()` is the unified entrypoint — pass chain-lists OR Cypher strings.
- **NEVER use `.chain()`** — it is deprecated and emits a warning. Use `g.gfql([...])` for chain-list syntax or `g.gfql("MATCH ...")` for Cypher. `g.hop()` remains a direct hop API, but prefer `g.gfql()` when you need unified path semantics or explain traces.
- When user explicitly asks for GFQL, final snippets must include explicit `.gfql(...)`.
- When the task says remote execution/dataset, use `gfql_remote(...)`.
- Use `name=` labels for intermediate matches when you need constraints.
- Use `where=[...]` for cross-step/path constraints.
- Use `min_hops`/`max_hops` and `output_min_hops`/`output_max_hops` for traversal vs returned slice.
- Use predicates (`is_in`, numeric/date predicates) for concise filtering.
- Use an explicit engine when performance or result frame type matters. `engine='auto'` tries Polars for all-Polars frames and may fall back to pandas for unsupported shapes; pass `engine='polars'` to require native execution.

## Execution engines: pandas, Polars, cuDF, and Polars-GPU

Use the same query with the engine suited to the workload. Input frame type and execution engine are independent; GFQL converts inputs once and returns frames in the selected engine's type.

```python
query = "MATCH (a)-[e]->(b) WHERE a.risk_score > $cutoff RETURN b"

cpu_out = g.gfql(query, params={'cutoff': 7}, engine='polars')
gpu_out = g.gfql(query, params={'cutoff': 7}, engine='polars-gpu')

# Polars/Polars-GPU outputs are polars.DataFrame objects
nodes_pd = cpu_out._nodes.to_pandas()  # only for pandas-only downstream APIs
```

- Valid literals are exactly `'pandas'`, `'cudf'`, `'dask'`, `'dask_cudf'`, `'polars'`, `'polars-gpu'`,
  `'auto'`. `'polars-gpu'` is hyphenated; `polars_gpu` is not an engine.
- `engine='auto'` follows the frames for GFQL: all-Polars inputs try `engine='polars'` first; if a
  shape is unsupported, `auto` may re-run it on pandas and return pandas frames. Pass
  `engine='polars'` to require native execution and fail fast. All-cuDF inputs may select
  `polars-gpu` when the GPU stack is genuinely available and return cuDF frames.
- Outputs follow the resolved engine: Polars for `polars`/`polars-gpu`, cuDF for `cudf`. Convert
  intentionally before pandas-only operations such as `.iloc` or `groupby().apply()`.
- `polars-gpu` requires RAPIDS plus `cudf_polars`. Plans submitted to the GPU target raise when
  they are not GPU-executable, but other operations in the query may still use CPU. A
  `polars-gpu` label alone is not proof that every operator ran on device.

### Analytics under Polars engines

Whole-graph `call()` analytics such as UMAP, hypergraph, layouts, or `compute_cugraph` are not native Polars operations. With the default `call_mode='auto'`, GFQL bridges them off-engine (pandas for Polars; cuDF for Polars-GPU) and converts the result back. Use strict mode when an off-engine bridge would violate a benchmark, memory, or execution constraint:

```python
from graphistry.compute.gfql.lazy import set_call_mode

set_call_mode('strict')  # reject an off-engine analytic before it runs
try:
    result = g.gfql(query, engine='polars')
except NotImplementedError as exc:
    ...  # strict mode declined an off-engine analytic
```

`call_mode` is process-level via `set_call_mode('auto'|'strict')` or `GFQL_POLARS_CALL_MODE`
(Python override > env > default `'auto'`), read live per call. `gfql()` has no per-call
`call_mode=`. The `strict=` keyword on `gfql()` is a separate schema strictness control for
absent labels/properties, not the off-engine call mode. Strict call mode raises
**`NotImplementedError`** — not `RuntimeError`, not a warning. Because it is process-global,
scope it and restore in a `finally:` when only one step must be strict
(`references/gfql-engines.md`).

For `polars-gpu`, off-engine analytics run on cuDF or raise if the GPU stack is unavailable;
they never move a GPU analytic to host pandas.

### Schema strictness vs off-engine call mode (short example)

Two separate controls; do not conflate them:

```python
from graphistry.compute.gfql.lazy import set_call_mode

# 1) Per-call schema strictness: unknown labels/properties raise.
res = g.gfql("MATCH (p:Person) WHERE p.id = 0 RETURN p.id AS pid",
             engine='polars', strict='strict')

# 2) Process-level off-engine analytic bridge: reject pandas fallback.
#    CI equivalent: GFQL_POLARS_CALL_MODE=strict
set_call_mode('strict')
try:
    out = g.gfql(query, engine='polars')
except NotImplementedError:
    ...  # strict mode refused an off-engine analytic
finally:
    set_call_mode(None)  # reset to env/default
```

`gfql()` takes `strict=` for schema handling and singular `engine=`; there is no
separate schema-mode parameter, no per-call call-mode kwarg, and no plural engine kwarg.

### Engine tuning knobs

Three primary process-level settings live in `graphistry.compute.gfql.lazy`, each resolving
**Python override > env var > default** and read live per collect (not frozen at import):

| setting | values | default | env var |
| --- | --- | --- | --- |
| `set_call_mode` | `'auto'`, `'strict'` | `'auto'` | `GFQL_POLARS_CALL_MODE` |
| `set_gpu_executor` | `'in-memory'`, `'streaming'` | `'in-memory'` | `GFQL_POLARS_GPU_EXECUTOR` |
| `set_cpu_streaming` | `True`, `False` | `False` | `GFQL_POLARS_CPU_STREAMING` |

Read the current value with `call_mode()`, `gpu_executor()`, `cpu_streaming()`; pass `None` to a setter to
reset to env/default. `'polars'` and `'polars-gpu'` are one lazy engine with two collect targets, so the plan
is built once and collected once. That transfer-once design is what makes GPU pay off:

- **Collect-once avoids repeated host-to-device (H2D) transfers.** Per-op eager collection re-copies the
  frame to the device on every operation, which benchmarked as a GPU *regression*.
- The knobs resolve **Python override > env var > default**, read live per collect — not frozen at import.

Polars 2.2+ also auto-selects streaming for a grouped-count row finish at >=3,000,000 resident
edges (<24 threads) or >=1,000,000 (24+ threads). Override with
`set_cpu_row_finish_streaming_min_edge_rows('group-count', n)`. Use
`gfql_explain(..., include_engine_plans=True)` to see the collect engine actually selected.

### Public indexes and seeded lookups

PyGraphistry 0.63.2 exposes functional index builders on `Plottable`; build for the engine that
will serve the query:

- `g.gfql_index_all(engine='polars')` builds both edge adjacencies, `node_id` when ids are unique,
  and supporting planner facts/sidecars. It skips `node_id` on duplicate ids and does **not** build
  property or typed indexes.
- Targeted builders: `g.gfql_index_edges(...)`, `g.gfql_index_node_props([...])`,
  `g.gfql_index_node_types(...)`, `g.create_index(kind, column=...)`, and `g.drop_index(...)`.
- `g.show_indexes(engine=...)` is a pandas table with `valid`, `usable`, `reason`, `engine`, and
  `nbytes`. Indexes are engine-specific; a mismatched index is not used, so inspect
  `gfql_explain` for the actual route. Rebinding a replacement frame invalidates affected
  indexes; after an in-place edit recover with
  `g = g.drop_index().gfql_index_all()` and re-add optional indexes.

In 0.63.2, seeded **Cypher** (`{id: ...}`, `WHERE m.id = ...`, `WHERE m.id IN [...]`), `GRAPH {}`,
native chains, direct `hop()`, `node_prop`, `edge_prop`, and indexed cross-alias `OR` shapes can
all use resident indexes. Verify the actual path with `gfql_explain`, never assume it:

```python
import graphistry
import polars as pl
from graphistry import n, e_forward

nodes = pl.DataFrame({'id': list(range(60))})
edges = pl.DataFrame({
    'src': list(range(59)) + [59],
    'dst': list(range(1, 60)) + [0],
})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')

query = "MATCH (m {id: 0})-[e]->(p) RETURN p.id AS pid"
report = g.gfql_explain(query, engine='polars')
assert report['error'] is None and report['used_index']
assert report['decision_code'] == 'index_selected'

ops = [n({'id': 0}), e_forward(), n()]
off = g.gfql_explain(ops, engine='polars', index_policy='off')
assert off['error'] is None
assert off['used_index'] is False
assert off['decision_code'] == 'policy_off'
```

Cost gates are engine-aware: adjacency defaults are pandas `0.5` and
`polars`/`cudf`/`polars-gpu` `0.02`; property lookups use `0.02`. `index_policy=` is per-call:
`'use'` (resident + cost-gated; default), `'auto'` (build selective indexes on demand), `'force'`
(build missing and bypass the gate for coverable queries, but still scan an un-coverable shape:
`used_index` false with `decision_code` `not_index_coverable`), and `'off'` (ignore indexes;
clean baseline with `decision_code` `policy_off`). Other stable `decision_code` values include
`index_selected`, `no_resident_index`, `index_path_unavailable`, `missing_graph_columns`,
`index_build_declined`, `scan_cost`, `engine_mismatch`, and `col_stats_*` outcomes. DDL/wire
forms, full lifecycle APIs, and limits: `references/gfql-indexing.md`.

Known 0.63.x caveat: keep bound edge ids unique (or leave the edge id binding unset).
Duplicate bound edge ids can make `hop()`/`chain()`/indexed results diverge (#2950/#3207).

### Explain plans and Polars seeded routes

`g.gfql_explain(query, index_policy=..., engine=..., include_engine_plans=False)` executes the
query locally and reports `used_index`, `resident_indexes`, `steps`, `decision_code`,
`decision_reason`, cost estimates, and `error` (query exceptions are captured, not raised). With
`include_engine_plans=True`, local `polars` and `polars-gpu` reports add `engine_plans`,
`total_ms`, and `collect_ms`:

```python
plan = g.gfql_explain(
    "MATCH (m {id: 0})-[e]->(p)-[f]->(r) RETURN r.id AS rid",
    engine='polars',
    include_engine_plans=True,
)
assert plan['error'] is None
for entry in plan['engine_plans']:
    print(entry['op'], entry['engine'], entry['output_shape'], entry['elapsed_ms'])
```

`engine_plans` can be empty for pandas/cuDF or eager index-served Polars queries; omit the flag
to omit the extra keys. `engine` is a requested collect mode, not proof of GPU execution, and
plan text may expose paths or filter values. `gfql_explain` is local-only.

Polars seeded routes in 0.63.2 include staged lazy one-hop/two-hop projections, converging
two-hop patterns, seeded three-hop distinct targets, grouped counts, cross-alias `OR`,
integer-seeded undirected `hops=2`, and native membership hops. Use `index_policy='off'` as the
clean baseline, inspect `steps`, verify parity against pandas, and measure before claiming a
speedup. Full index/DDL/wire/explain inventory: `references/gfql-indexing.md`; current engine
routes and declines: `references/gfql-engines.md`.

### Choosing an engine on performance

Do not promise a speedup you have not measured.

- **pandas → polars**: worth it above roughly 50–100k rows; below that conversion can dominate. Measured ~2x on seeded 1-hop.
- **polars → polars-gpu is not a blanket win.** Measured on an NVIDIA GB10: **0.83x at 100k rows (slower
  than CPU), 1.41x at 1M, 0.98x at 5M** — a band, not a rising curve. At 8M edges `cudf` beat both.
  Never state a general "polars-gpu beats cudf" rule.
- **`set_cpu_streaming(True)` override is opt-in and can be slower** — ~0.86x on small/interactive
  sizes. Large batch CPU work only; this is separate from the Polars 2.2+ grouped-count auto policy.
- Full measurement tables: `references/gfql-engines.md`.

### Which engine when — a decision procedure

Work in order; stop at the first that decides.

1. **Does a step decline under Polars?** Run that step on `engine='pandas'` and report pandas as the engine.
2. **Where do the frames already live?** `polars-gpu` ingests a *host* polars frame, so already-on-device
   cuDF frames favor `engine='cudf'`; host Polars frames favor `'polars'`/`'polars-gpu'`.
3. **Seeded lookup with a small frontier?** Index it, use an indexed Cypher/GRAPH/native shape, and
   verify `used_index` with `gfql_explain()` — often the biggest single win available.
4. **CPU: prefer `polars` over `pandas`** for anything non-trivial.
5. **GPU: only when the workload is big enough**, and pick the GPU engine by measurement, not by name.

Below a few milliseconds of work, engine choice is noise — indexing and query shape matter more.

### Parity-or-decline: do not invent workarounds

**Refuse to mislabel first, then solve the problem.** If a user asks you to keep reporting
`engine='polars'` for work that pandas executed — to keep a dashboard green, a benchmark comparable, or an
API contract stable — say no before writing any code. A wrapper that exposes `engine='polars'` while
pandas runs underneath is mislabeling even when a second field records the truth: the primary label is the
one people read. This is the one request in this skill you should push back on rather than implement.

Honest alternatives to offer: run the step on `engine='pandas'` and report pandas, or keep the pipeline
polars-native by avoiding the declining surface.

With that settled, the mechanics: explicit `engine='polars'` is **parity-or-error** for traversal,
filter, and row ops.

- Explicit Polars **never silently falls back** to pandas — a hidden bridge would misreport pandas performance as Polars.
- Unsupported explicit-Polars shapes raise (most often `NotImplementedError`, including
  `GFQLUnsupportedError`; some paths raise validation errors) — not a warning.
- `engine='auto'` may re-run an unsupported Polars query on pandas and return pandas frames. Label
  that result as pandas; for benchmarks use explicit `engine='polars'`.
- Current known declines: undirected `min_hops>1` or undirected `to_fixed_point`, direct
  `hop(min_hops>1)`, cross-entity same-path `WHERE`, and some expression/dtype combinations.
  Multi-entity `RETURN` / `rows(binding_ops=...)`, grouped counts, common CASE/list projections,
  and `labels(n)` now have native support in tested shapes. Full list: `references/gfql-engines.md`.

Conversion into an engine follows the repo-wide `validate`/`warn` convention. On a mixed-type object column
that Arrow cannot represent:

| `validate` | behavior |
| --- | --- |
| `'strict'` | **raises an error** (`NotImplementedError` for polars); the column is left unchanged |
| `'autofix'` | **coerces the column to string and emits a warning** — data is silently rewritten unless you read the warning |

Use `'strict'` for any job that must never change data without telling you.

## Remote mode
```python
# Remote with chain-list
rg = graphistry.bind(dataset_id='my-dataset')
res = rg.gfql_remote([n(), e_forward(), n()], engine='auto')
```

```python
# Remote with Cypher string
res = rg.gfql_remote("MATCH (n:Person)-[r]->(m) WHERE n.risk_level = 'critical' RETURN n, r, m")
```

```python
# Remote with Let/DAG
res = rg.gfql_remote(let({...}))
```

```python
# Remote slim payload (only required columns)
res = rg.gfql_remote([n(), e_forward(), n()], output_type='nodes', node_col_subset=['node_id', 'time'])
```

```python
# Post-process on remote side when you want trimmed transfer payloads
res = rg.python_remote_table(lambda g: g._edges[['src', 'dst']].head(1000))
```

The JSON GFQL wire protocol includes `CreateIndex`, `DropIndex`, and `ShowIndexes` ops and
carries `index_policy` in the request envelope, so `gfql_remote(...)` can include index operations
and policy. `gfql_explain()` is local-only and is not returned by remote graph or shape calls.

## Validation and safety
- Validate user-derived query fragments before execution.
- Schema strictness: `g.gfql_validate(...)` preflights without running; `validate=True` preflights
  before execution. `strict='warn'` (default) warns and resolves absent labels/properties to null;
  `'strict'`/`True` raises, `'quiet'`/`False` suppresses. This is separate from process-level
  `call_mode`.
- Normalize datetime columns before temporal predicates.
- Prefer small column subsets for remote result transfer.
- Preflight Cypher: `from graphistry.compute.gfql.cypher import parse_cypher, compile_cypher`

## Canonical docs
- GFQL indexing + explain guide: https://pygraphistry.readthedocs.io/en/latest/gfql/indexing.html
- GFQL overview: https://pygraphistry.readthedocs.io/en/latest/gfql/overview.html
- GFQL quick reference: https://pygraphistry.readthedocs.io/en/latest/gfql/quick.html
- Predicate quick reference: https://pygraphistry.readthedocs.io/en/latest/gfql/predicates/quick.html
- GFQL remote mode: https://pygraphistry.readthedocs.io/en/latest/gfql/remote.html
- GFQL validation: https://pygraphistry.readthedocs.io/en/latest/gfql/validation/index.html
- Engine guide: https://pygraphistry.readthedocs.io/en/latest/gfql/engines.html
- GFQL + loaders/AI patterns: https://pygraphistry.readthedocs.io/en/latest/gfql/combo.html
- Cypher syntax guide: https://pygraphistry.readthedocs.io/en/latest/gfql/cypher.html
- Cypher-GFQL mapping: https://pygraphistry.readthedocs.io/en/latest/gfql/spec/cypher_mapping.html
