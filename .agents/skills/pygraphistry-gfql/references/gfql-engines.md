# GFQL engines — behavior, measurements, and decline boundaries

Verified against PyGraphistry 0.63.2 (tag `2f1ec38303c5b42434ee87acc734236644d2fdce`).
The decision rules live in `SKILL.md`; index and explain detail lives in `gfql-indexing.md`.

## Engine selection and `auto`

GFQL compute resolves `engine='auto'` from the input frames:

- pandas frames → pandas; all-Polars frames → `polars`; all-cuDF frames → `cudf`, or
  `polars-gpu` when the process probe confirms a usable GPU stack.
- With all-Polars frames, `auto` tries explicit `engine='polars'` first. If that raises
  `NotImplementedError`, `auto` re-runs the query on pandas and returns pandas frames.
  With policy hooks, `auto` currently takes the pandas path.
- With all-cuDF frames, `auto` may select `polars-gpu` when `cudf` + `cudf_polars` and a real
  GPU collect succeed; it routes the result back to cuDF frames. Otherwise it uses the
  legacy cuDF path.
- Explicit `engine='polars'` requires native Polars: unsupported traversal/filter/row shapes
  raise `NotImplementedError` rather than falling back. Use explicit engines for parity
  checks and benchmarks, and record the actual result frame type.
- `polars-gpu` requires RAPIDS plus `cudf_polars`. Plans submitted to the GPU target raise
  when they are not GPU-executable, but other query stages may still use CPU operations.
  A `polars-gpu` label alone does not prove every operator ran on device; use
  `gfql_explain(..., include_engine_plans=True)` plus timing/memory evidence.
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
`gfql_explain(..., include_engine_plans=True)` reports the chosen collect engine.

### Index

Seeded chain query on 200k nodes / 1.6M edges, polars: **8.90ms → 1.68ms (5.3x)** with an
`edge_out_adj` index. Cypher `{id: ...}`, `WHERE m.id = ...`, `WHERE m.id IN [...]`, `GRAPH {}`,
and native chains now also have indexed paths in 0.63.2. Measure the shape and verify the
path with `gfql_explain()`; details live in `gfql-indexing.md`.

## Explain and Polars plans

`g.gfql_explain(query, index_policy='use', engine='auto', include_engine_plans=False)`
executes the query locally under a trace. It reports `used_index`, `resident_indexes`,
`steps`, `decision_code`, `decision_reason`, cost estimates, and `error`. With
`include_engine_plans=True`, local `polars` and `polars-gpu` runs also return
`engine_plans`, `total_ms`, and `collect_ms`. See `gfql-indexing.md` for the full field
inventory and caveats.

## Polars seeded query routes

These shapes have dedicated native Polars routes when the shape, seed size, dtypes, frame
mode, and index state satisfy their gates. `report["steps"]` reports the route/seam;
verify parity against pandas and measure before claiming a speedup.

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
  `report["steps"]` to see the actual route. Rebind the frame to invalidate indexes.
- `gfql_index_all()` builds both adjacencies, unique `node_id`, and supporting planner
  facts/sidecars; it skips `node_id` on duplicate ids and does not build property or typed
  indexes.
- Cost gates default to `0.5` for pandas and `0.02` for `polars`/`cudf`/`polars-gpu`;
  property lookups use `0.02`. `index_policy` is `'use'`, `'auto'`, `'force'`, or `'off'`.
- `index_policy='force'` bypasses the cost gate for coverable queries but still scans an
  un-coverable shape. `index_policy='off'` is the clean scan baseline.

## Call mode and schema strictness

`set_call_mode()` is process-global, so scope it with a `try`/`finally` and restore it when
only one step needs `'strict'`. There is no per-call `call_mode=` parameter; a request is
tracked upstream in [pygraphistry#1778](https://github.com/graphistry/pygraphistry/issues/1778).

`gfql(..., strict=...)` is separate from off-engine `call_mode`: it chooses absent
label/property/schema strictness (`'warn'` default, `'strict'`, `'quiet'`; booleans map
`True`→strict and `False`→quiet). Resolution is explicit argument → bound schema → default.
Use `g.gfql_validate(...)` or `g.gfql(..., validate=True)` to preflight. The released
`gfql()` parameters include `query, engine, output, policy, where, language, params,
validate, shortest_path_backend`, and `strict`; `index_policy` is accepted by the
`Plottable.gfql` wrapper and is per-call.

## Source anchors

PyGraphistry 0.63.2 (tag commit `2f1ec38303c5b42434ee87acc734236644d2fdce`):

- `graphistry/Engine.py` — `resolve_engine` and `POLARS_ENGINES`.
- `graphistry/compute/gfql_unified.py` — Polars/cuDF `auto` routes and fallback behavior.
- `graphistry/compute/gfql/lazy/__init__.py` — call mode, GPU executor, CPU streaming, row-finish
  streaming policy, GPU `raise_on_fail`.
- `graphistry/compute/gfql/lazy/engine/polars/{chain,hop_eager,row_pipeline}.py` — native
  coverage and decline boundaries.
- `graphistry/compute/gfql/strictness.py` — strictness resolution.
- `docs/source/gfql/engines.rst` and `docs/source/gfql/strict_mode.rst`.
