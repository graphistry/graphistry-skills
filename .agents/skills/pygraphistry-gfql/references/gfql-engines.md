# GFQL engines — behavior, measurements, and decline boundaries

Verified against PyGraphistry 0.63.2.
The decision rules live in `SKILL.md`; index and explain detail lives in `gfql-indexing.md`.

## Engine selection and `auto`

GFQL compute resolves `engine='auto'` from the input frames:

- pandas frames → pandas; all-Polars frames → `polars`; all-cuDF frames → `cudf`, or
  `polars-gpu` when the process probe confirms a usable GPU stack.
- With all-Polars frames, `auto` tries explicit `engine='polars'` first. If that raises
  `NotImplementedError`, `auto` re-runs the query on pandas and returns pandas frames.
  With non-`None` `policy=` hooks, `auto` currently takes the pandas path before trying
  the Polars route (`_policied_auto_serves_via_pandas_until_the_polars_route_emits_hooks`).
- With all-cuDF frames, `auto` may select `polars-gpu` when `cudf` + `cudf_polars` and a
  real GPU collect succeed; it routes the result back to cuDF frames. Otherwise it uses
  the legacy cuDF path.
- Explicit `engine='polars'` requires native Polars for traversal/filter/row shapes:
  unsupported shapes raise `NotImplementedError` rather than falling back. A successful
  explicit run is still **not proof that no pandas work occurred** in 0.63.2:
  - an edges-only graph on a multi-alias/Cypher binding path may call
    `materialize_nodes()` without an explicit engine; its input-engine resolution maps
    Polars to pandas and can convert the edge table through pandas and back;
  - `policy=` hooks on `engine='auto'` take the pandas path (above);
  - whole-graph `call()` analytics without a native Polars implementation bridge under
    `call_mode='auto'` unless strict;
  - direct or Cypher-level procedure paths can choose their own backend outside the
    traversal/row pipeline.
  For the strictest Polars run, bind both `.nodes(...)` and `.edges(...)` explicitly, pass
  `engine='polars'`, keep `policy=None`, set `set_call_mode('strict')` around non-native
  `call()` analytics, and still verify the actual result frames.
- `polars-gpu` requires RAPIDS plus `cudf_polars`. `'polars'` and `'polars-gpu'` are one
  lazy engine with two collect targets (plan once, collect once); host-to-device upload is
  paid per collect, so repeated eager per-op collection is the GPU pitfall. A
  `polars-gpu` label in `engine_plans` is the requested collect mode, not proof that every
  operator ran on device; verify with `cudf_polars` execution evidence and timing/memory.
- Valid engine literals are exactly `'pandas'`, `'cudf'`, `'dask'`, `'dask_cudf'`,
  `'polars'`, `'polars-gpu'`, and `'auto'`. `polars_gpu` is not an engine.
- Result frames follow the resolved engine: Polars for `polars`/`polars-gpu`, cuDF for
  `cudf`. Convert intentionally before pandas-only downstream APIs.

## Measured performance

Figures below are local measurements from the earlier engine calibration, not re-measured
for 0.63.2. Re-measure the actual query, data, and installed library versions before making
a performance claim.

### CPU: pandas vs polars (seeded 1-hop, polars engine)

| graph | pandas | polars |
| --- | --- | --- |
| 10k nodes / 80k edges | 3.06ms | 1.53ms |
| 200k nodes / 1.6M edges | 12.77ms | 6.97ms |

Upstream additionally reports 5.6–38x on the Cypher row-pipeline surface at 1M rows, and places the
pandas→polars crossover at roughly 50–100k rows.

### GPU: NVIDIA GB10, string-keyed graphs

| workload | `polars` (CPU) | `cudf` | `polars-gpu` |
| --- | --- | --- | --- |
| 1.6M edges, 2-hop | 486.9ms | 322.6ms | **284.8ms** |
| 8M edges, 1-hop | 1379.4ms | **762.8ms** | 1499.6ms |
| 8M edges, 2-hop | 2433.5ms | **1376.6ms** | 3410.0ms |

Single-hop `MATCH (a)-[e]->(b) WHERE ... RETURN b` across sizes: **0.83x at 100k rows (GPU slower than
CPU), 1.41x at 1M, 0.98x at 5M.**

`polars-gpu` wins a middle band and loses to CPU Polars at 8M edges, where `cudf` is ~2x faster than
either. Two upstream facts explain the shape: `cudf_polars` still ingests a *host* polars frame (so
already-on-device cuDF frames skip a transfer `polars-gpu` pays), and multi-hop GPU fusion is an
acknowledged follow-up where the win "dilutes".

### CPU streaming

`set_cpu_streaming(True)` opts CPU Polars collects into Polars' streaming engine. Earlier
measurements showed ~1.04–1.11x on large traversals (10M nodes / 80M edges) but ~0.86x — a
regression — on small/interactive sizes, so the explicit override defaults off.

Separately, on Polars 2.2+ GFQL auto-selects streaming for a grouped-count row finish once
the resident edge graph reaches 3,000,000 rows below 24 threads or 1,000,000 rows at 24+
threads. Override with `set_cpu_row_finish_streaming_min_edge_rows('group-count', n)`.
`gfql_explain(..., include_engine_plans=True)` reports the chosen collect engine. The collect
policy is version-gated (source records verified Polars 2.0+/2.2+ behavior), so record Polars
versions and re-measure after upgrades.

### Index

Seeded chain query on 200k nodes / 1.6M edges, polars: **8.90ms → 1.68ms (5.3x)** with an
`edge_out_adj` index. Cypher `{id: ...}`, `WHERE m.id = ...`, `WHERE m.id IN [...]`, `GRAPH {}`,
and native chains now also have indexed paths in 0.63.2. Measure the shape and verify the
path with `gfql_explain()`; details live in `gfql-indexing.md`.

### Measurement hygiene

- Report exact `graphistry`, `polars`, `cudf`, `cudf_polars`, and CUDA versions with any timing;
  Polars collect behavior and GPU availability are version-dependent.
- Use fresh-process AB/BA pairing and alternate engine order across repeated cells; do not infer
  a query delta from one fixed ON→OFF order.
- Do not subtract cumulative process `VmHWM`/`ru_maxrss` peaks when setup or index build can
  dominate; record setup and query phases separately.
- For GPU claims, require `cudf_polars` execution evidence plus timing/memory—not just an
  `engine_plans` label. Split solver time from wrapper/setup time for off-engine analytics.

## Explain and Polars plans

`g.gfql_explain(query, index_policy='use', engine='auto', include_engine_plans=False)`
executes the query locally under a trace (like SQL `EXPLAIN ANALYZE`); it is not a dry run.
It reports `used_index`, `resident_indexes`, `steps`, `decision_code`, `decision_reason`,
cost estimates, and `error`. With `include_engine_plans=True`, local `polars` and
`polars-gpu` runs also return `engine_plans`, `total_ms`, and `collect_ms`. See
`gfql-indexing.md` for the full field inventory and caveats.

`report['engine']` is resolved from the input/request before execution; it does not prove
which engine ran if `auto` falls back. To verify the actual engine, execute the same query
and inspect its frame type (`isinstance(result._nodes, pl.DataFrame)`), and read the
`engine_plans` collect entries. `report['steps']` can include `op: fast_path` entries;
`used_index` ignores those fast paths, so inspect `steps` for the route actually taken.

## Polars seeded query routes

These shapes have dedicated native Polars routes when the shape, seed size, dtypes, frame
mode, and index state satisfy their gates. `report["steps"]` reports the route/seam and
whether it served or declined; verify parity against pandas and measure before claiming a
speedup. These are fast paths, not necessarily index paths: `used_index` may be false while
a fast path serves.

- Cypher and native seeded lookups from known ids using resident indexes, including `IN`
  lists and `GRAPH { ... }` forms.
- Staged lazy seeded one-hop and two-hop projections, plus converging two-hop patterns such
  as `MATCH (a)-[e1]->(x)<-[e2]-(b) WHERE a.id IN [...] AND b.id IN [...] RETURN DISTINCT x.id`.
- Seeded three-hop distinct-target projections and shared-count shapes.
- Grouped edge counts in `WITH`/`RETURN`, keyed by node ids or relationship payloads.
- Cross-alias `OR` candidate gathering when both branches have indexed node equality or
  membership and the required indexes are usable.
- Integer-seeded undirected two-hop shapes (`e_undirected(hops=2, to_fixed_point=False)`)
  when no edge id is bound; general undirected `min_hops>1` still declines.
- Native membership hops on eager Polars with integral seeds and resident node-id and
  outgoing adjacency indexes; unsupported seed/predicate shapes keep the general path.
- `labels(n)` projection and guarded constant-string property subscripts on declared node
  bindings; list-backed labels, non-boolean flags, and relationship forms may still decline.

## Surfaces that decline under explicit `engine='polars'`

Known current declines (non-exhaustive):

- undirected `min_hops>1` and undirected `to_fixed_point`
- a direct `hop(min_hops>1)` (forward/reverse `min_hops>1` is native in the GFQL chain
  context; use `gfql()` instead of the direct `hop()` entrypoint)
- cross-entity same-path `WHERE`
- some expression/dtype combinations, such as map literals and certain temporal or
  predicate shapes

Do not assume multi-entity `RETURN` / `rows(binding_ops=...)`, grouped counts, common
CASE/list projections, or `labels(n)` decline any more: tested 0.63.2 shapes now run
natively. When an explicit Polars query does decline, run it on `engine='pandas'`/`'cudf'`
and report that engine, or accept that `engine='auto'` may return pandas frames. Never label
pandas fallback output as Polars.

## Index surface summary

`gfql-indexing.md` is the detailed reference. Core rules:

- Build with `g.gfql_index_all()`, `g.gfql_index_edges(...)`,
  `g.gfql_index_node_props(...)`, `g.gfql_index_node_types(...)`, or
  `g.create_index(...)`; inspect with `g.show_indexes(engine=...)`.
- Indexes are engine-specific. A `usable=False` row in `show_indexes()` means that index
  cannot serve the query; the planner may use another usable index/fast path or scan. Read
  `report["steps"]` to see the actual route. Rebinding a replacement frame invalidates
  indexes; an in-place edit cannot be detected by the structural fingerprint.
- `gfql_index_all()` builds both adjacencies, unique `node_id`, and supporting planner
  facts/sidecars; it skips `node_id` on duplicate ids and does not build property or typed
  indexes.
- Cost gates default to `0.5` for pandas and `0.02` for `polars`/`cudf`/`polars-gpu`;
  property lookups use `0.02`. `index_policy` is `'use'`, `'auto'`, `'force'`, or `'off'`.
- `index_policy='force'` bypasses the cost gate for coverable queries but still scans an
  un-coverable shape (`decision_code='not_index_coverable'`), and it is not a blanket
  result-parity guarantee. `index_policy='off'` disables index paths only—not every
  GFQL/Polars fast path—so inspect `steps` and result frame types.
- Known 0.63.2 result-divergence caveats (undirected `to_fixed_point` wave-front and
  repeated bound edge ids) are listed in `gfql-indexing.md`; compare against
  `index_policy='off'` where relevant.

## Call mode and schema strictness

`set_call_mode()` is process-global, so scope it with a `try`/`finally` and restore it when
only one step needs `'strict'`. There is no per-call `call_mode=` parameter; a request is
tracked upstream in [pygraphistry#1778](https://github.com/graphistry/pygraphistry/issues/1778).
It governs whole-graph `call()` analytics without a native Polars implementation.

- Native CPU graph plugins registered `native_polars=True` (`compute_graphblas`,
  `compute_networkit`, `compute_igraph`, `compute_scipy`, `compute_pagerank`,
  `layout_igraph`) run natively on Polars and are not bridged.
- Other whole-graph `call()` analytics without a native plugin (`umap`, `hypergraph`,
  `compute_cugraph`, `layout_cugraph`, `layout_graphviz`, `collapse`) run off-engine under
  `call_mode='auto'` (pandas for `polars`, cuDF for `polars-gpu`) and raise
  `NotImplementedError` under `call_mode='strict'`. `polars-gpu` never moves a GPU analytic
  to host pandas; if cuDF is unavailable it raises.
- Direct and Cypher-level procedure paths can have their own backend selection; inspect the
  result frames/procedure contract rather than assuming `set_call_mode` controls them.

`gfql(..., strict=...)` is separate from off-engine `call_mode`: it chooses absent
label/property/schema strictness (`'warn'` default, `'strict'`, `'quiet'`; booleans map
`True`→strict and `False`→quiet). Resolution is explicit argument → bound schema → default.
`g.gfql_validate(...)` is the zero-execution preflight; `g.gfql(..., validate=True)` validates
then executes; `gfql_explain()` also executes under a trace. The released `gfql()` parameters
include `query, engine, output, policy, where, language, params, validate,
shortest_path_backend`, and `strict`; `index_policy` is accepted by the `Plottable.gfql`
wrapper and is per-call.

## Source anchors

- `graphistry/Engine.py` — `resolve_engine` and `POLARS_ENGINES`.
- `graphistry/compute/gfql_unified.py` — Polars/cuDF `auto` routes, policy-hook routing, and
  fallback behavior.
- `graphistry/compute/gfql/lazy/__init__.py` — call mode, GPU executor, CPU streaming,
  row-finish streaming policy, GPU `raise_on_fail`.
- `graphistry/compute/gfql/lazy/engine/polars/{chain,hop_eager,row_pipeline}.py` — native
  coverage, edges-only materialization, and decline boundaries.
- `graphistry/compute/gfql/strictness.py` — strictness resolution.
- `docs/source/gfql/engines.rst` and `docs/source/gfql/strict_mode.rst`.
