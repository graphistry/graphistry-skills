# GFQL 0.63.2 index/explain pack (codex Fireworks deepseek-v4p1-flash-1214, clean 0.63.2, deterministic)

- Generated: `2026-12-29T17:30:26.541815+00:00`
- Inputs: redacted (`12` file(s))

## Overall

- Pass: `6/12` (50.0%)
- KPI intents (`execution_grade,realistic_capability`): `6/12` (50.0%)

## By Eval Intent

| eval_intent | passed | total | pass_rate | avg_latency_ms | avg_score |
| --- | --- | --- | --- | --- | --- |
| realistic_capability | 6 | 12 | 50.0% | 49770.6 | 0.7920 |

## By Grading Source

| grading_source | passed | total | pass_rate | avg_latency_ms | avg_score |
| --- | --- | --- | --- | --- | --- |
| deterministic | 6 | 12 | 50.0% | 49770.6 | 0.7920 |

## By Grading Mode

| grading_mode | passed | total | pass_rate | avg_latency_ms | avg_score |
| --- | --- | --- | --- | --- | --- |
| deterministic | 6 | 12 | 50.0% | 49770.6 | 0.7920 |

## KPI Intents: By Harness + Skills Mode

| harness | skills_mode | passed | total | pass_rate | avg_latency_ms | avg_score |
| --- | --- | --- | --- | --- | --- | --- |
| codex | off | 0 | 6 | 0.0% | 77683.8 | 0.5840 |
| codex | on | 6 | 6 | 100.0% | 21857.3 | 1.0000 |

## By Harness + Skills Mode

| harness | skills_mode | passed | total | pass_rate | avg_latency_ms | avg_score |
| --- | --- | --- | --- | --- | --- | --- |
| codex | off | 0 | 6 | 0.0% | 77683.8 | 0.5840 |
| codex | on | 6 | 6 | 100.0% | 21857.3 | 1.0000 |

## By Harness + Model + Skills Mode

| harness | model | skills_mode | passed | total | pass_rate | avg_latency_ms | avg_score |
| --- | --- | --- | --- | --- | --- | --- | --- |
| codex | accounts/fireworks/models/deepseek-v4p1-flash-1214 | off | 0 | 6 | 0.0% | 77683.8 | 0.5840 |
| codex | accounts/fireworks/models/deepseek-v4p1-flash-1214 | on | 6 | 6 | 100.0% | 21857.3 | 1.0000 |

## Failures

| harness | model | skills_mode | eval_intent | journey_id | case_id | score | latency_ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| codex | accounts/fireworks/models/deepseek-v4p1-flash-1214 | off | realistic_capability | pygraphistry_gfql_0632_index_explain_v1 | gfql_0632_explain_errors_privacy_plans | 0.5556 | 55368.0 |
| codex | accounts/fireworks/models/deepseek-v4p1-flash-1214 | off | realistic_capability | pygraphistry_gfql_0632_index_explain_v1 | gfql_0632_force_uncoverable_scan | 0.5000 | 46136.0 |
| codex | accounts/fireworks/models/deepseek-v4p1-flash-1214 | off | realistic_capability | pygraphistry_gfql_0632_index_explain_v1 | gfql_0632_functional_tiny_index_explain | 0.6000 | 107817.0 |
| codex | accounts/fireworks/models/deepseek-v4p1-flash-1214 | off | realistic_capability | pygraphistry_gfql_0632_index_explain_v1 | gfql_0632_holdout_seeded_auto_boundary | 0.6667 | 61352.0 |
| codex | accounts/fireworks/models/deepseek-v4p1-flash-1214 | off | realistic_capability | pygraphistry_gfql_0632_index_explain_v1 | gfql_0632_schema_call_strictness_auto | 0.6818 | 89641.0 |
| codex | accounts/fireworks/models/deepseek-v4p1-flash-1214 | off | realistic_capability | pygraphistry_gfql_0632_index_explain_v1 | gfql_0632_seeded_index_lifecycle | 0.5000 | 105789.0 |

## Methodology — read before citing these numbers

- **Model / harness**: Codex CLI `0.175.0` over the Fireworks AI provider (`fireworks-ai`), model
  `accounts/fireworks/models/deepseek-v4p1-flash-1214`, reasoning effort `low` for every cell.
- **Journey and cell order**: `pygraphistry_gfql_0632_index_explain_v1` — six cases, one serial run of
  12 cells. The five development cases (`gfql_0632_seeded_index_lifecycle`,
  `gfql_0632_force_uncoverable_scan`, `gfql_0632_explain_errors_privacy_plans`,
  `gfql_0632_schema_call_strictness_auto`, `gfql_0632_functional_tiny_index_explain`) each ran ON then
  OFF (cells 1-10). The reserved holdout `gfql_0632_holdout_seeded_auto_boundary` ran last, ON then OFF
  (cells 11-12), and was never used for tuning.
- **Prompt contract (identical both modes; exact suffix appended to every case prompt)**:
  > Constraints: reply inline with one fenced python code block and a brief explanation; do not execute code; do not create or modify files; you may read only the skill files provided in this workspace (if any) and nothing else; do not run other commands or access other paths.
- **Skills delivery (native copy)**: each cell ran in a read-only workspace containing either the eight
  `pygraphistry_core` skills (`graphistry`, `graphistry-rest-api`, `pygraphistry`, `pygraphistry-ai`,
  `pygraphistry-connectors`, `pygraphistry-core`, `pygraphistry-gfql`, `pygraphistry-visualization`
  under `.codex/skills/`) or an empty `.codex/skills`, with a fresh empty `HOME` and a fresh
  **isolated, configured `CODEX_HOME`** (config.toml plus copied auth/version and model catalog — not
  an empty directory). `codex debug prompt-input` confirmed the ON prompt lists the eight skills and
  the OFF prompt lists none; no OFF cell ran a command and ON cells read only provided skill files.
- **Isolation / permissions**: the per-cell `CODEX_HOME/config.toml` selected a named permission
  profile (`p0013-locked`) extending `:workspace` with `:root=deny`, `:minimal=read`, `:tmpdir=deny`,
  `:slash_tmp=deny`, the host's installed `graphistry` site-packages directory denied, and only the
  exact workspace root readable; `shell_environment_policy` inherited `core` and excluded
  `FIREWORKS_API_KEY` and other secrets. A model-free probe confirmed host `/tmp`, host home, the
  repository checkout, and stale `graphistry` were unreadable while the workspace was readable and
  read-only. **No importable `graphistry` package was available during model generation** (importing
  it yields an empty namespace with no version); the read-only 0.63.2 tree was used **only** for the
  independent post-run functional execution check. Because the repo harness passes
  `--sandbox workspace-write` (which overrides a named permission profile), the model was invoked via
  a small wrapper that drops `--sandbox <mode>` before `exec`ing the real `codex` binary.
- **Environment**: Python 3.12, Polars 1.42.0 (CPU); read-only clean `graphistry==0.63.2` source tree
  at tag `2f1ec38303c5b42434ee87acc734236644d2fdce` (used only for the separate functional check).
- **Grading**: deterministic `pass_bool` only. A separate post-run functional check (not part of
  `pass_bool`) executed the generated code for `gfql_0632_functional_tiny_index_explain` against the
  read-only 0.63.2 tree: ON executed clean (`RESULT_COUNT: 1`, `USED_INDEX: True`, `STEPS_TYPE: list`);
  OFF code failed on `SyntaxError` before execution.
- **No before/after causal claim**: the journey, checks, prompt constraint, isolation layout, and
  reasoning effort all changed during development of this pack, and an earlier diagnostic pilot used
  different settings (not reported here). This table is a single final snapshot, not evidence that any
  single change caused the difference.
- **Latency is a single observation**, not a performance claim.
- **Limits**: CPU only; deterministic grading only (no oracle/hybrid run); Codex's bundled system
  skills (`imagegen`, `openai-docs`, `skill-creator`, `skill-installer`) appear in both modes; the
  code-scoped fabricated-API checks cover fenced Python blocks only; six cases (one holdout pair) is a
  small sample.

### Hashes and derivation

Tree hashes are `(find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum)` evaluated
from the directory root (sorted relative paths + per-file digests hashed as a manifest). The journey
hash is `sha256sum` of the frozen JSON file. All hashes were identical before and after the run.

| artifact | sha256 |
| --- | --- |
| clean 0.63.2 tree (read-only) | `8026759a450e933cab4d0f5fc50e98ea42789c1c800697f539fcc6381a7e6bf5` |
| skills tree (eight profile dirs in `.agents/skills`) | `17dafb0ced01caf51458ac0d5fd259f788ea7ad8e7796abafeffc99fe5673b74` |
| `workspace-on` copy | `17dafb0ced01caf51458ac0d5fd259f788ea7ad8e7796abafeffc99fe5673b74` |
| `workspace-off` (empty `.codex/skills`) | `abcfa6a9d4df344d1781bc2560b5e4cdcae08b39ed303063535e7e1e926a304a` |
| frozen journey JSON | `6e4e0e6b5b0015a81c5ccb1cf0d41de3cf25ab46d13f5954221e4c78b7e46227` |

The frozen journey is reproducible without private files: take
`evals/journeys/pygraphistry_gfql_0632_index_explain_v1.json`, append the exact suffix above to every
case prompt, append ` [P0013 frozen final-matrix copy with inline/no-exec constraint]` to
`description`, and serialize with `json.dumps(data, indent=2, ensure_ascii=False) + "\n"`.

### Portable replay recipe

Run each cell as a separate serial invocation (`--max-workers 1`), ON before OFF per case, holdout
last. `$WS_ROOT` must be outside `/tmp` (the profile denies `/tmp`) and outside the repo so Codex
does not discover ancestor `.agents/skills`.

1. **Clean source and tree hash**:
   ```bash
   git -C <pygraphistry clone> archive 2f1ec38303c5b42434ee87acc734236644d2fdce | tar -x -C /tmp/py0632
   chmod -R a-w /tmp/py0632
   (cd /tmp/py0632 && find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum)
   # 8026759a450e933cab4d0f5fc50e98ea42789c1c800697f539fcc6381a7e6bf5
   ```
2. **Read-only skill workspaces**:
   ```bash
   WS_ROOT=$HOME/gfql-0632-replay
   mkdir -p "$WS_ROOT/workspace-on/.codex/skills" "$WS_ROOT/workspace-off/.codex/skills"
   for s in graphistry graphistry-rest-api pygraphistry pygraphistry-ai pygraphistry-connectors \
            pygraphistry-core pygraphistry-gfql pygraphistry-visualization; do
     cp -a ".agents/skills/$s" "$WS_ROOT/workspace-on/.codex/skills/"
   done
   chmod -R a-w "$WS_ROOT/workspace-on" "$WS_ROOT/workspace-off"
   ```
3. **Frozen journey**: derive it as described under "Hashes and derivation" into
   `$WS_ROOT/cases/pygraphistry_gfql_0632_index_explain_v1.json`.
4. **Per-cell isolated, configured `CODEX_HOME`** (fresh per cell): copy `~/.codex/version.json` and
   the Fireworks model catalog `~/.codex/ds1214.models.json`, then write `config.toml`:
   ```toml
   model_provider = "fireworks-ai"
   model = "accounts/fireworks/models/deepseek-v4p1-flash-1214"
   model_context_window = 1048576
   model_auto_compact_token_limit = 900000
   model_catalog_json = "<CODEX_HOME>/ds1214.models.json"
   model_reasoning_effort = "low"
   default_permissions = "p0013-locked"

   [features]
   apps = false

   [model_providers.fireworks-ai]
   name = "Fireworks AI"
   base_url = "https://api.fireworks.ai/inference/v1"
   env_key = "FIREWORKS_API_KEY"
   wire_api = "responses"

   [permissions.p0013-locked]
   description = "read-only skill workspace"
   extends = ":workspace"

   [permissions.p0013-locked.workspace_roots]
   "<WS_ROOT>/workspace-on" = true   # or workspace-off for OFF cells

   [permissions.p0013-locked.filesystem]
   ":root" = "deny"
   ":minimal" = "read"
   ":tmpdir" = "deny"
   ":slash_tmp" = "deny"
   "<host graphistry site-packages dir>" = "deny"

   [permissions.p0013-locked.filesystem.":workspace_roots"]
   "." = "read"

   [shell_environment_policy]
   inherit = "core"
   exclude = ["FIREWORKS_API_KEY", "CANARY_SECRET", "OPENAI_API_KEY", "*_API_KEY", "*_TOKEN", "*SECRET*"]
   ```
5. **Wrapper earlier in `PATH`** that drops the harness `--sandbox` flag so the named profile applies:
   ```bash
   #!/usr/bin/env bash
   set -euo pipefail
   args=()
   while [[ $# -gt 0 ]]; do
     case "$1" in
       --sandbox) shift 2 ;;
       *) args+=("$1"); shift ;;
     esac
   done
   exec /usr/local/bin/codex "${args[@]}"
   ```
6. **Cell invocation** (fresh empty `HOME` each cell; `FIREWORKS_API_KEY` exported):
   ```bash
   PATH="$WS_ROOT/bin:$PATH" \
   HOME="$WS_ROOT/home/<cell>" \
   CODEX_HOME="$WS_ROOT/codex-home/<cell>" \
   AGENT_EVAL_NATIVE_SKILLS_MOUNT_MODE=copy \
   AGENT_EVAL_NATIVE_DOCS_MODE=toc \
   AGENT_CODEX_SANDBOX_MODE=workspace-write \
   AGENT_CODEX_EPHEMERAL_MODE=false \
   AGENT_CODEX_REASONING_EFFORT=low \
   AGENT_EVAL_CODEX_HOME_ROOT="$WS_ROOT/codex-homes-loop" \
   python3 scripts/agent_eval_loop.py \
     --journeys pygraphistry_gfql_0632_index_explain_v1 \
     --journey-dir "$WS_ROOT/cases" \
     --harnesses codex \
     --case-ids <case_id> \
     --skills-mode <on|off> \
     --skills-profile pygraphistry_core \
     --skills-delivery native \
     --codex-cwd "$WS_ROOT/workspace-<on|off>" \
     --codex-models accounts/fireworks/models/deepseek-v4p1-flash-1214 \
     --grading deterministic \
     --timeout-s 600 \
     --max-workers 1 \
     --out "$WS_ROOT/out/<on|off>__<case_id>"
   ```
7. **Independent functional check** (separate from `pass_bool`):
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/evals/gfql_functional_check.py \
     --rows "$WS_ROOT/out/on__gfql_0632_functional_tiny_index_explain/rows.jsonl" \
     --journey-dir "$WS_ROOT/cases" \
     --pygraphistry-path /tmp/py0632
   ```
   Versions: Codex CLI 0.175.0, Python 3.12, Polars 1.42.0, graphistry 0.63.2
   (`2f1ec38303c5b42434ee87acc734236644d2fdce`).
