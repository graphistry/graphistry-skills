# graphistry-skills

Skill files for AI agents (including Claude Code and OpenAI Codex) to better use the Graphistry ecosystem.

Graphistry is a graph intelligence ecosystem with fast-moving capabilities across graph ETL/shaping, visualization, GFQL graph querying, and AI workflows. These skills help agents use more of that surface area correctly and reach good results faster.

Strong frontier models often already know core Graphistry/PyGraphistry patterns due to ecosystem maturity and backward compatibility. The skills add high-value guidance on newer features, preferred workflow patterns, and safer/more reliable execution details.

## Skills Coverage

- `graphistry`: shared router across JavaScript/TypeScript, Python, and REST; its JavaScript routes point to `graphistry-js` and the runtime specialists.
- `graphistry-js`: JavaScript/TypeScript router for browser embeds, React, Node uploads, and GFQL. The `graphistry` umbrella ships in the same plugin pack as this router and its specialists.
- `graphistry-js-react`, `graphistry-js-node`, `graphistry-js-gfql`: runtime-specific npm package guides.

- `graphistry-rest-api`: REST specialist for auth, upload lifecycle, URL controls, sessions, and sharing safety.
- `graphistry-mcp`: viz MCP specialist for driving a live visualization session from an external MCP client.
- `pygraphistry`: Python SDK router.
- `pygraphistry-core`: auth, shaping, and first plot workflows.
- `pygraphistry-visualization`: bindings/encodings/layout/privacy/share patterns.
- `pygraphistry-gfql`: GFQL extraction/pattern workflows — chain-list syntax, Cypher strings, Let/DAG bindings, GRAPH constructors, remote execution.
- `pygraphistry-ai`: embedding, UMAP/DBSCAN, anomaly workflows.
- `pygraphistry-connectors`: connector/integration workflows.

The `graphistry` umbrella router ships in `graphistry-js-pack` with the JavaScript router and its specialists. It also routes Python and REST questions; install the matching `pygraphistry-*` and `graphistry-rest-api` specialists from the combined install example below when those interfaces are in scope.

## Install

For Graphistry JavaScript/TypeScript work, include the JS router and specialist skills:

```bash
npx skills add graphistry/graphistry-skills --agent codex --agent claude-code \
  --skill graphistry --skill graphistry-js --skill graphistry-js-react --skill graphistry-js-node --skill graphistry-js-gfql --yes
```


Recommended (mixed SDK + REST usage):

```bash
npx skills add graphistry/graphistry-skills \
  --agent codex \
  --agent claude-code \
  --skill graphistry \
  --skill graphistry-rest-api \
  --skill graphistry-js \
  --skill graphistry-js-react \
  --skill graphistry-js-node \
  --skill graphistry-js-gfql \
  --skill graphistry-mcp \
  --skill pygraphistry \
  --skill pygraphistry-core \
  --skill pygraphistry-gfql \
  --skill pygraphistry-visualization \
  --skill pygraphistry-ai \
  --skill pygraphistry-connectors \
  --yes
```

## Skill Scope

This repository intentionally includes two skill tiers:

- User-facing published skills: `graphistry*` routers/specialists and `pygraphistry*` guides (the install snippets above list the JS skills).
- Internal maintainer skills live under `.agents/skills/internal/` (for example: `.agents/skills/internal/plan`, `.agents/skills/internal/eval-otel`, `.agents/skills/internal/benchmarks`) and are marked `metadata.internal: true`.

Internal maintainer skills are kept in-repo for contributor workflows and are not part of the default end-user install set.

REST-only minimal install:

```bash
npx skills add graphistry/graphistry-skills \
  --agent codex \
  --agent claude-code \
  --skill graphistry \
  --skill graphistry-rest-api \
  --skill graphistry-js \
  --skill graphistry-js-react \
  --skill graphistry-js-node \
  --skill graphistry-js-gfql \
  --yes
```

## How To Use

- For REST endpoint tasks, ask directly for endpoint-level output (for example: "show curl for PersonalKey -> JWT and upload dataset with private sharing URL").
- For Python SDK tasks, ask for PyGraphistry workflows (for example: "table to graph + plot with bindings + privacy").
- For mixed workflows, ask for both in one prompt; `graphistry` routes to the right specialist skill.

## Claude Code Example (Live URL)

Run from a project where these skills are installed and `graphistry` + `pandas` are available.

```bash
export GRAPHISTRY_USERNAME="your_user"
export GRAPHISTRY_PASSWORD="your_pass"
export GRAPHISTRY_SERVER="hub.graphistry.com"
export GRAPHISTRY_PROTOCOL="https"

PROMPT='Using Bash tool calls, run (without creating files) a tiny PyGraphistry
cyber hunt demo (5-10 rows) with realistic devices/users/processes/ips/domains
and event entities that include explicit event_time timestamps, include node and
edge type fields, style with icons plus risk coloring, set
graphistry.privacy(mode='"'"'public'"'"', notify=False), call plot(render=False),
and print only the final live URL.'

claude -p \
  --model opus \
  --permission-mode bypassPermissions \
  --tools Bash \
  "$PROMPT"
```

Sample output (validated on `2026-02-21`, `model=opus`, runtime `~68.2s`):

```text
https://hub.graphistry.com/graph/graph.html?dataset=17743ba9ff3549729fdb4d9c1c071bbc&type=arrow&viztoken=e968954a-c0e5-4206-85a6-3d950817a6d4&usertag=ef9e6f8d-pygraphistry-0.50.6&splashAfter=1771659185&info=true
```

## REST Example (Snippet Ask)

Example prompt:

```text
Provide a concise Graphistry REST snippet that:
1) gets JWT via /api-token-auth/ from env vars,
2) uploads dataset via /api/v2/upload/datasets/ with private visibility,
3) prints graph.html?dataset=... URL.
```

## Evals

These skills are regularly benchmarked and tuned against standard Graphistry user journeys (baseline vs skills, multiple runtimes/models).

For reproducible commands and sweep workflows, see [DEVELOP.md](DEVELOP.md).

Current checked-in benchmark packs show skills improving pass rates significantly:

### Full sweep (`claude`, all suites, 63 cases × 2)

| | Skills ON | Skills OFF | Delta |
|---|---|---|---|
| **Pass rate** | 45/63 (71%) | 12/63 (19%) | **+52pp (3.7x)** |
| **Avg score** | 0.90 | 0.66 | +0.24 |
| **Avg latency** | 23.4s | 46.6s | **2x faster** |
| **Regressions** | | | **0** |

33 cases flip from fail to pass with skills. Zero cases regress.

### Per-suite detail

- PyGraphistry suite (baseline isolation sweep, `codex`, `skills=both`, 56 cases × 2):
  - `skills=on`: **91% pass (51/56)**, avg `47.4s`
  - `skills=off`: **52% pass (29/56)**, avg `46.4s`
  - **Delta: +39pp pass rate improvement**
- REST suite (phase2 full sweep, `codex`, REST journeys, `skills=both`, 33 cases × 2):
  - `skills=on`: **90.9% pass (30/33)**, avg `13.0s`
  - `skills=off`: **27.3% pass (9/33)**, avg `17.0s`
  - **Delta: +63.6pp pass rate improvement**
- GFQL expansion suite (`claude`, GFQL Cypher/Let/DAG/functional journeys, `skills=both`, 33 cases × 2):
  - `skills=on`: **82% pass (27/33)**, avg score 0.95
  - `skills=off`: **6% pass (2/33)**
  - **Delta: +76pp pass rate improvement**
  - Separate functional execution check (code actually runs with pygraphistry): 4/7 produce correct results
- GFQL Polars engine pack (`claude`, Polars/Polars-GPU engine journey, `skills=both`, 7 cases × 2, verified-clean `graphistry==0.58.0`):
  - `skills=on`: 85.7% pass (6/7), avg score 0.94, avg `70.3s`
  - `skills=off`: 85.7% pass (6/7), avg score 0.92, avg `102.1s`
  - **No pass-rate delta.** Skills reached the same answers ~1.45x faster; both arms fail the same case. Kept as a regression harness, not as evidence of improvement.
  - Claude only (`codex` credits exhausted). An earlier +28.6pp figure for this pack was retracted after an agent under evaluation patched the installed library mid-sweep — see the report's methodology section.

See:
- [benchmarks/reports/2026-03-01-baseline-isolation-sweep.md](benchmarks/reports/2026-03-01-baseline-isolation-sweep.md) - PyGraphistry suite benchmark
- [benchmarks/reports/2026-03-07-rest-phase2-full-sweep.md](benchmarks/reports/2026-03-07-rest-phase2-full-sweep.md) - REST suite benchmark
- [benchmarks/reports/2026-03-21-gfql-expansion.md](benchmarks/reports/2026-03-21-gfql-expansion.md) - GFQL expansion benchmark
- [benchmarks/reports/2026-07-25-gfql-polars-engines.md](benchmarks/reports/2026-07-25-gfql-polars-engines.md) - GFQL Polars engine benchmark
- [benchmarks/README.md](benchmarks/README.md) - full benchmark pack history

## Docs

- [Contributor/dev workflows and sweep commands](DEVELOP.md)
- [Contributing guide](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of conduct](CODE_OF_CONDUCT.md)
- [License](LICENSE)
- [Report generator](scripts/benchmarks/make_report.py)
- [Scenario coverage audit tool](scripts/benchmarks/scenario_coverage_audit.py)
- [Benchmark artifact structure](benchmarks/README.md)
- [Release guide (maintainers)](RELEASE.md)
- [Latest eval sweep plan](plans/fresh-eval-sweep-2026-02-28/plan.md)
