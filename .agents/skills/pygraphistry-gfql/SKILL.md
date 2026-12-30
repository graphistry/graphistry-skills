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
  version-sensitive GFQL APIs. Proactively suggest when the user wants multi-hop traversal,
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

## Quick start — Cypher
```python
# Simple pattern match
g2 = g.gfql("MATCH (p:Person)-[r:KNOWS]->(q:Person) WHERE p.age > 30 RETURN p.name, q.name")

# Parameterized + ordering
g2 = g.gfql(
    "MATCH (n) WHERE n.score > $cutoff RETURN n.id, n.score ORDER BY n.score DESC LIMIT $top_n",
    params={"cutoff": 50, "top_n": 10},
)
```

## Quick start — chain-list
```python
from graphistry import n, e_forward

g2 = g.gfql([
    n({'type': 'person'}),
    e_forward({'relation': 'transfers_to'}, min_hops=1, max_hops=3),
    n({'risk': True}),
])
```

## Two syntaxes, one entrypoint

`g.gfql()` accepts chain-list (Python AST objects) **and** Cypher strings and auto-detects the
language from the argument type (pass `language="cypher"` to force Cypher). Use chain-lists for
programmatic composition and Cypher for readability/pattern matching. `g.gfql(...)` is the unified
entrypoint; **never use deprecated `.chain()`**. `g.hop()` stays available as a direct hop API, but
prefer `g.gfql()` for unified path semantics and explain traces. For remote datasets use
`gfql_remote(...)`. Full clause/function inventory and label-column mapping:
`references/gfql-cypher.md`.

## GRAPH constructor and Let/DAG bindings

```python
from graphistry import n, e_forward, let, ref, gt

# Subgraph as a graph object (not a table)
subgraph = g.gfql("GRAPH { MATCH (a)-[r]->(b) WHERE a.risk_score > 7 }")

# Named bindings forming a DAG; ref() reads the referenced binding's output graph
result = g.gfql(let({
    'people_graph': [n({'type': 'person'}), e_forward(), n()],
    'high_risk': ref('people_graph', [n({'risk_score': gt(0.8)}), e_forward(max_hops=2), n()]),
}), output='high_risk')
```

Independent bindings operate on the root graph. See `references/gfql-cypher.md` for multi-stage
DAGs, nested `let` scope rules, and the GRAPH/USE pipeline form.

## Targeted patterns (high signal)

```python
# Edge query filtering
g2 = g.gfql([n(), e_forward(edge_query="type == 'replied_to' and submolt == 'X'"), n()])

# Same-path constraints with where + compare/col
from graphistry import col, compare
g2 = g.gfql(
    [n(name='a'), e_forward(name='e'), n(name='b')],
    where=[compare(col('a', 'owner_id'), '==', col('b', 'owner_id'))],
)

# Traverse 2-4 hops but only return hops 3-4
g2 = g.gfql([e_forward(min_hops=2, max_hops=4, output_min_hops=3, output_max_hops=4)])
```

Directions: `e_forward()` (source→destination), `e_reverse()` (destination→source),
`e_undirected()` (both), `e()` (any). Use `name=` labels for constraints, `where=[...]` for
cross-step/path predicates, `min_hops`/`max_hops` vs `output_min_hops`/`output_max_hops`, and
predicate helpers (`is_in`, numeric/date predicates) for concise filters.

## Indexes, explain, and policy (quick cues)

`g.gfql_explain(query, index_policy=..., engine=..., include_engine_plans=False)` **executes** the
query under a trace (like SQL `EXPLAIN ANALYZE`), not a dry run. `g.gfql_validate(...)` is the
zero-execution preflight; `g.gfql(..., validate=True)` validates then executes. `gfql_explain()` is
local-only and returns a plain dict (`error`, `used_index`, `steps`, `decision_code`,
`decision_reason`, `resident_indexes`, `engine`, cost estimates): check `error` first, use bracket
access, and verify exact keys/codes in `references/gfql-indexing.md` (which holds the full decision
table). With `include_engine_plans=True`, local `polars`/`polars-gpu` reports add `engine_plans`
(possibly empty without a collect), `total_ms`, and `collect_ms`; plan text may expose local paths
or filter values, so review before sharing.

Common signals: `index_selected` (check `steps` for which step used it); `not_index_coverable`
(force still scans); `policy_off` (the `index_policy='off'` index baseline — `off` disables index paths
only, not other GFQL/Polars fast paths); `scan_cost`, `index_path_unavailable`, `no_resident_index`
(read `decision_reason` and `steps` before rebuilding — cost/semantic declines are not fixed by a
rebuild); `error` not None (query failure captured; `decision_code` can be `None` without a traced
decision).

Lifecycle: `g.gfql_index_all(engine='polars')` builds both edge adjacencies, `node_id` when ids
are unique, and supporting planner facts/sidecars (not property or typed indexes); add
`gfql_index_edges(...)`, `gfql_index_node_props([...])`, `gfql_index_node_types(...)`, or
`create_index(kind, column=...)`, and inspect via `g.show_indexes(engine=...)` (`valid`, `usable`,
`reason`, `nbytes`). Rebinding a replacement frame invalidates affected indexes; after an in-place
edit recover with `g = g.drop_index().gfql_index_all()` (the structural fingerprint can still show
`valid=True` after an in-place edit). `index_policy=` is per-call: `use` (default), `auto`, `force`
(builds missing indexes; still scans un-coverable shapes), `off` (index baseline).

```python
import graphistry, polars as pl

nodes = pl.DataFrame({'id': list(range(60)), 'email': [f'u{i}@example.test' for i in range(60)]})
edges = pl.DataFrame({'src': list(range(59)) + [59], 'dst': list(range(1, 60)) + [0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
query = "MATCH (m {id: 0})-[e]->(p) RETURN p.id AS pid"
report = g.gfql_explain(query, engine='polars')
assert report['error'] is None and report['used_index'] is True
assert report['decision_code'] == 'index_selected'

off = g.gfql_explain(query, engine='polars', index_policy='off')
assert off['error'] is None and off['used_index'] is False
assert off['decision_code'] == 'policy_off'
```

### Index build and inspect (short)

```python
gi = g.gfql_index_all(engine='polars').gfql_index_node_props(['email'], engine='polars')
print(gi.show_indexes(engine='polars')[['name', 'kind', 'valid', 'usable', 'reason', 'nbytes']])
```

`show_indexes` is a pandas table: `valid` is freshness (rebinding clears it), `usable` adds engine
compatibility for the requested query engine, and `reason` explains a decline. `node_prop` covers
strings, integers, categoricals, timestamps, floats, and Booleans; nulls and float NaNs are
excluded. `gfql_index_all()` skips `node_id` on duplicate node ids (seeded traversal still works).
Index memory is `show_indexes(...)['nbytes'].sum()`. Full index kinds, decision table, DDL/wire
forms, lifecycle and limits: `references/gfql-indexing.md`.

## Execution engines

Valid engine literals are exactly `'pandas'`, `'cudf'`, `'dask'`, `'dask_cudf'`, `'polars'`,
`'polars-gpu'`, and `'auto'` (`polars_gpu` is not an engine). Input frame type and engine are
independent; outputs follow the resolved engine.

- `engine='auto'` follows the input frames: all-Polars inputs try `polars` first and may re-run an
  unsupported shape on pandas (returning pandas frames); all-cuDF inputs may select `polars-gpu`
  when the GPU stack is genuinely available. Inspect the actual result frame type
  (`isinstance(result._nodes, pl.DataFrame)`); `report['engine']` is resolved before the query and
  does not prove which engine ran.
- Explicit `engine='polars'` requires native traversal/filter/row ops: unsupported shapes raise
  (usually `NotImplementedError`) rather than falling back. It is not a guarantee that no pandas work
  occurs: an edges-only multi-alias query may materialize nodes in the default engine, `policy=`
  hooks on `engine='auto'` take the pandas path, and non-native whole-graph `call()` analytics
  bridge unless `set_call_mode('strict')`.
- `polars-gpu` requires RAPIDS plus `cudf_polars`. A `polars-gpu` label in `engine_plans` is the
  requested collect mode, not proof that operators ran on device; verify with `cudf_polars`
  execution evidence and timing/memory.
- Native CPU graph plugins registered `native_polars=True` (`compute_graphblas`,
  `compute_networkit`, `compute_igraph`, `compute_scipy`, `compute_pagerank`, `layout_igraph`) run
  natively on Polars and are not bridged. Other whole-graph `call()` analytics without a native
  plugin (`umap`, `hypergraph`, `compute_cugraph`, `layout_cugraph`, `layout_graphviz`, `collapse`) bridge under
  `call_mode='auto'`, and raise `NotImplementedError` under `set_call_mode('strict')` (or
  `GFQL_POLARS_CALL_MODE=strict`). There is no per-call `call_mode=` kwarg; scope process-global
  settings with `try/finally`.
- `strict=` on `gfql()` is a separate per-call schema control (absent label/property handling:
  `'warn'` default, `'strict'`, `'quiet'`; booleans map `True`→strict, `False`→quiet), not call
  mode. `gfql()` takes `strict=` and singular `engine=` — no schema-mode parameter, no per-call
  call-mode kwarg, no plural engine kwarg.

```python
from graphistry.compute.gfql.lazy import set_call_mode

res = g.gfql("MATCH (p:Person) WHERE p.id = 0 RETURN p.id AS pid", engine='polars', strict='strict')
set_call_mode('strict')   # CI: GFQL_POLARS_CALL_MODE=strict
try:
    out = g.gfql(query, engine='polars')
except NotImplementedError:
    ...                   # strict mode refused an off-engine analytic
finally:
    set_call_mode(None)   # reset to env/default
```

Knobs (`set_call_mode`, `set_gpu_executor`, `set_cpu_streaming`) resolve Python override > env var >
default and are read live per collect. `'polars'`/`'polars-gpu'` are one lazy engine with two
collect targets (plan once, collect once) — repeated per-op H2D uploads are the GPU pitfall. Full
engine behavior, version/measurement notes, and decline list:
`references/gfql-engines.md`.

## Choosing an engine and parity-or-decline

1. If a step declines under Polars, run that step on `engine='pandas'` and report pandas.
2. Use `polars` for CPU workloads; pick GPU engines by measurement, not by name.
3. For seeded lookups, index a coverable shape and verify `used_index` with `gfql_explain()`.
4. Do not promise a speedup you have not measured; `polars-gpu` is not a blanket win.

**Never mislabel.** If asked to keep reporting `engine='polars'` for pandas-executed work, say no;
offer pandas labeling or a polars-native route instead. Explicit-`polars` declines raise (most often
`NotImplementedError`); `engine='auto'` may return pandas frames, which must be labeled pandas.
Mixed-type object columns on Arrow: `validate='strict'` raises, `validate='autofix'` coerces to
string and warns — prefer `'strict'` when data must not change silently.

## Quick caveats

- Bound edge ids should be unique (or left unbound): duplicate bound edge ids can make
  `hop()`/`chain()`/indexed results diverge.
- Undirected `to_fixed_point` wave-front hops have a known indexed-vs-scan node-set divergence
  (upstream strict xfail test); compare against `index_policy='off'` before trusting parity.
- Index `valid` is structural (identity + shape): an in-place frame edit can leave `valid=True`, so
  call `drop_index()`/`gfql_index_all()` after mutating in place.
- `LazyFrame` inputs run natively without indexes; explicit-Polars index builds raise
  (`GfqlIndexNotImplementedError`) — collect and rebind, or let `auto` materialize a pandas index.
- `show_indexes(engine='polars-gpu')` can mark a Polars-built index unusable with an engine-mismatch
  reason; check `usable`/`reason` rather than assuming.
- In Cypher, use alias-qualified node predicates (`WHERE m.id = ...`) rather than bare `WHERE id`.

## Validation and safety
- `g.gfql_validate(...)` is the zero-execution preflight; `g.gfql(..., validate=True)` validates
  then executes; `strict=` is absent-label/property handling, not process-level `call_mode`.

```python
g.gfql_validate("MATCH (p) WHERE p.id = 0 RETURN p.id")   # preflight, no execution
```
- Preflight Cypher: `from graphistry.compute.gfql.cypher import parse_cypher, compile_cypher`.
- Validate user-derived query fragments; normalize datetime columns before temporal predicates.
- Prefer small column subsets for remote result transfer.
- Index vs scan results can diverge in known cases (e.g. undirected `to_fixed_point`); verify parity
  against `index_policy='off'` where relevant (see `references/gfql-indexing.md`).

## Remote mode

```python
import graphistry
from graphistry import e_forward, gt, let, n, ref

rg = graphistry.bind(dataset_id='my-dataset')
res = rg.gfql_remote([n(), e_forward(), n()], engine='auto')
res = rg.gfql_remote("MATCH (n:Person)-[r]->(m) WHERE n.risk_level = 'critical' RETURN n, r, m")
res = rg.gfql_remote(let({
    'people_graph': [n({'type': 'person'}), e_forward(), n()],
    'high_risk': ref('people_graph', [n({'risk_score': gt(0.8)})]),
}), output='high_risk')
res = rg.gfql_remote([n(), e_forward(), n()], output_type='nodes', node_col_subset=['node_id', 'time'])
```

The JSON GFQL wire protocol includes `CreateIndex`, `DropIndex`, and `ShowIndexes` ops and carries
`index_policy` in the request envelope; `gfql_explain()` is local-only. Wire details:
`references/gfql-indexing.md`.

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
