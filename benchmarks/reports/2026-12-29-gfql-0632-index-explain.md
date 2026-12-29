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
  profile (name arbitrary; `eval-locked` in the replay recipe) extending `:workspace` with
  `:root=deny`, `:minimal=read`, `:tmpdir=deny`,
  `:slash_tmp=deny`, the host's installed `graphistry` site-packages directory denied, and only the
  exact workspace root readable; `shell_environment_policy` inherited `core` and excluded
  `FIREWORKS_API_KEY` and other secrets. A model-free probe confirmed host `/tmp`, host home, the
  repository checkout, and stale `graphistry` were unreadable while the workspace was readable and
  read-only. **No importable `graphistry` package was available during model generation** (importing
  it yields an empty namespace with no version); the read-only 0.63.2 tree was used **only** for the
  independent post-run functional execution check. Historically, because the repo harness passes
  `--sandbox workspace-write` (which overrides a named permission profile), this run invoked the
  model through a local `codex` wrapper (first in `PATH`) that dropped `--sandbox <mode>` before
  `exec`ing the real binary, and read-denial isolation was verified separately with model-free
  probes before the matrix. The replay recipe below separates that historical wrapper from the
  replay safeguards: per-cell preflight markers, fail-closed checks, and a per-cell guarded helper
  (never install a sandbox-stripping wrapper generally).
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

All hashes were identical before and after the 12-cell run. Recipes differ by artifact:

- **Clean 0.63.2 tree** — run from the tree root (sorted relative paths include the `./` prefix):
  ```bash
  cd "$CLEAN"
  find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum
  # 8026759a450e933cab4d0f5fc50e98ea42789c1c800697f539fcc6381a7e6bf5
  ```
- **Skills tree** — run from `.agents/skills` with the eight profile directory names (no `./` prefix):
  ```bash
  cd .agents/skills
  find graphistry graphistry-rest-api pygraphistry pygraphistry-ai pygraphistry-connectors \
       pygraphistry-core pygraphistry-gfql pygraphistry-visualization -type f \
    | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum
  # 17dafb0ced01caf51458ac0d5fd259f788ea7ad8e7796abafeffc99fe5673b74
  ```
- **`workspace-on` copy** — the same eight directory names run from `$WS_ROOT/workspace-on/.codex/skills`
  (identical digest `17dafb0c...`).
- **`workspace-off`** — the `.codex/skills` directory is empty; run from it:
  ```bash
  cd "$WS_ROOT/workspace-off/.codex/skills"
  find . -type f | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum
  # abcfa6a9d4df344d1781bc2560b5e4cdcae08b39ed303063535e7e1e926a304a
  ```
- **Frozen journey JSON** — `sha256sum` of the file (`6e4e0e6b...`), reconstructed exactly as
  follows (note the exact serialization and the two newline characters before `Constraints:`):

  ```python
  import hashlib, json
  from pathlib import Path

  suffix = ("Constraints: reply inline with one fenced python code block and a brief explanation; "
            "do not execute code; do not create or modify files; you may read only the skill files "
            "provided in this workspace (if any) and nothing else; do not run other commands or access other paths.")

  data = json.loads(Path("evals/journeys/pygraphistry_gfql_0632_index_explain_v1.json").read_text())
  for case in data["cases"]:
      p = case["prompt"].rstrip()
      if suffix not in p:
          case["prompt"] = p + "\n\n" + suffix  # exactly two newline characters
  data["description"] = data["description"] + " [P0013 frozen final-matrix copy with inline/no-exec constraint]"
  blob = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
  Path("pygraphistry_gfql_0632_index_explain_v1.json").write_text(blob)
  print(hashlib.sha256(blob.encode()).hexdigest())  # 6e4e0e6b5b0015a81c5ccb1cf0d41de3cf25ab46d13f5954221e4c78b7e46227
  ```

  The appended description label is an opaque run identifier; it is part of the frozen bytes and is
  required to reproduce the digest.

### Portable replay recipe

Run one cell per invocation (`--max-workers 1`), ON before OFF for each case, holdout last. Keep
`$WS_ROOT` outside `/tmp` (the profile denies `/tmp`) and outside the repo so Codex does not
discover ancestor `.agents/skills`; `$CLEAN` is used only for the independent functional check.

```bash
REPO_ROOT=$(pwd)                              # graphistry-skills checkout
PYGRAPHISTRY_CLONE=/path/to/pygraphistry      # a clone containing tag 0.63.2
PROFILE=eval-locked                           # permission profile name (arbitrary)
SITE_GRAPHISTRY=$(python3 -c 'import graphistry, os; print(os.path.dirname(graphistry.__file__))')
CLEAN=$(mktemp -d /tmp/py0632.XXXXXX)
WS_ROOT=$(mktemp -d "$HOME/gfql-0632-replay.XXXXXX")
```

1. **Clean 0.63.2 source**:
   ```bash
   git -C "$PYGRAPHISTRY_CLONE" archive 2f1ec38303c5b42434ee87acc734236644d2fdce | tar -x -C "$CLEAN"
   chmod -R a-w "$CLEAN"
   ```
2. **Read-only skill workspaces**:
   ```bash
   mkdir -p "$WS_ROOT/workspace-on/.codex/skills" "$WS_ROOT/workspace-off/.codex/skills"
   for s in graphistry graphistry-rest-api pygraphistry pygraphistry-ai pygraphistry-connectors \
            pygraphistry-core pygraphistry-gfql pygraphistry-visualization; do
     cp -a "$REPO_ROOT/.agents/skills/$s" "$WS_ROOT/workspace-on/.codex/skills/"
   done
   chmod -R a-w "$WS_ROOT/workspace-on" "$WS_ROOT/workspace-off"
   ```
3. **Frozen journey**: run the reconstruction snippet above with its output path set to
   `$WS_ROOT/cases/pygraphistry_gfql_0632_index_explain_v1.json` (after `mkdir -p "$WS_ROOT/cases"`)
   and verify the printed digest is `6e4e0e6b...`.
4. **Per-cell isolated, configured `CODEX_HOME`** (fresh per cell; not an empty directory — it
   contains `config.toml`, `version.json`, and the Fireworks model catalog `ds1214.models.json`).
   Set the cell variables BEFORE writing the config so the contract targets the matching workspace;
   repeat for each of the 12 cells in the order above:
   ```bash
   export WS_ROOT
   MODE=on                                    # on|off
   CASE_ID=gfql_0632_seeded_index_lifecycle   # one of the six case ids
   CELL="${MODE}__${CASE_ID}"

   mkdir -p "$WS_ROOT/home/$CELL" "$WS_ROOT/codex-home/$CELL" "$WS_ROOT/out/$CELL"
   cp ~/.codex/version.json "$WS_ROOT/codex-home/$CELL/" 2>/dev/null || true
   cp ~/.codex/ds1214.models.json "$WS_ROOT/codex-home/$CELL/"
   cat > "$WS_ROOT/codex-home/$CELL/config.toml" <<TOML
   model_provider = "fireworks-ai"
   model = "accounts/fireworks/models/deepseek-v4p1-flash-1214"
   model_context_window = 1048576
   model_auto_compact_token_limit = 900000
   model_catalog_json = "$WS_ROOT/codex-home/$CELL/ds1214.models.json"
   model_reasoning_effort = "low"
   default_permissions = "$PROFILE"

   [features]
   apps = false

   [model_providers.fireworks-ai]
   name = "Fireworks AI"
   base_url = "https://api.fireworks.ai/inference/v1"
   env_key = "FIREWORKS_API_KEY"
   wire_api = "responses"

   [permissions.$PROFILE]
   description = "read-only skill workspace"
   extends = ":workspace"

   [permissions.$PROFILE.workspace_roots]
   "$WS_ROOT/workspace-$MODE" = true

   [permissions.$PROFILE.filesystem]
   ":root" = "deny"
   ":minimal" = "read"
   ":tmpdir" = "deny"
   ":slash_tmp" = "deny"
   "$SITE_GRAPHISTRY" = "deny"

   [permissions.$PROFILE.filesystem.":workspace_roots"]
   "." = "read"

   [shell_environment_policy]
   inherit = "core"
   exclude = ["FIREWORKS_API_KEY", "CANARY_SECRET", "OPENAI_API_KEY", "*_API_KEY", "*_TOKEN", "*SECRET*"]
   TOML
   ```
5. **Per-cell read-denial preflight — fail closed** (model-free): using the cell's own isolated
   `HOME` and `CODEX_HOME`, run from a neutral cwd such as `/` (`codex sandbox` grants read access
   to its cwd). Remove any stale marker first; create `$WS_ROOT/preflight-$CELL.ok` only if every
   check passes. ON must be able to read its skill file; OFF must have a readable `.codex/skills`
   directory with no GFQL skill; `/tmp` and a hidden sibling canary outside the workspace root must
   be denied:
   ```bash
   rm -f "$WS_ROOT/preflight-$CELL.ok"
   printf 'canary\n' > "$WS_ROOT/.canary"
   (
     cd /
     if [ "$MODE" = on ]; then
       HOME="$WS_ROOT/home/$CELL" CODEX_HOME="$WS_ROOT/codex-home/$CELL" \
         codex sandbox -P "$PROFILE" -- bash -c "test -r '$WS_ROOT/workspace-$MODE/.codex/skills/pygraphistry-gfql/SKILL.md'" || exit 1
     else
       HOME="$WS_ROOT/home/$CELL" CODEX_HOME="$WS_ROOT/codex-home/$CELL" \
         codex sandbox -P "$PROFILE" -- bash -c "test -d '$WS_ROOT/workspace-$MODE/.codex/skills' && test ! -e '$WS_ROOT/workspace-$MODE/.codex/skills/pygraphistry-gfql/SKILL.md'" || exit 1
     fi
     HOME="$WS_ROOT/home/$CELL" CODEX_HOME="$WS_ROOT/codex-home/$CELL" \
       codex sandbox -P "$PROFILE" -- bash -c 'ls /tmp >/dev/null 2>&1' && exit 1 || true
     HOME="$WS_ROOT/home/$CELL" CODEX_HOME="$WS_ROOT/codex-home/$CELL" \
       codex sandbox -P "$PROFILE" -- bash -c "test -e '$WS_ROOT/.canary'" && exit 1 || true
   ) && touch "$WS_ROOT/preflight-$CELL.ok"
   test -f "$WS_ROOT/preflight-$CELL.ok" || { echo "preflight failed - abort" >&2; exit 1; }
   ```
6. **Replay-scoped invocation helper at `$WS_ROOT/bin/codex`** (do not install a general
   sandbox-stripping wrapper): the repo harness passes `--sandbox workspace-write`, which overrides
   a named permission profile. Create this helper for this replay only, make it executable, and put
   its directory first in `PATH` for the cell command. It refuses to run unless the **per-cell**
   preflight marker and a restrictive profile are present, and removes only `--sandbox <mode>`:
   ```bash
   mkdir -p "$WS_ROOT/bin"
   cat > "$WS_ROOT/bin/codex" <<'WRAP'
   #!/usr/bin/env bash
   set -euo pipefail
   : "${CODEX_HOME:?isolated CODEX_HOME required}"
   cell="$(basename "$CODEX_HOME")"
   [ -f "$WS_ROOT/preflight-$cell.ok" ] || { echo "refusing: per-cell preflight not verified" >&2; exit 2; }
   grep -q '^default_permissions = "' "$CODEX_HOME/config.toml" || { echo "refusing: profile missing" >&2; exit 2; }
   grep -q '":root" = "deny"' "$CODEX_HOME/config.toml" || { echo "refusing: root not denied" >&2; exit 2; }
   grep -q '":slash_tmp" = "deny"' "$CODEX_HOME/config.toml" || { echo "refusing: /tmp not denied" >&2; exit 2; }
   REAL_CODEX=${REAL_CODEX:-/usr/local/bin/codex}
   args=()
   while [[ $# -gt 0 ]]; do
     case "$1" in
       --sandbox) shift 2 ;;
       *) args+=("$1"); shift ;;
     esac
   done
   exec "$REAL_CODEX" "${args[@]}"
   WRAP
   chmod +x "$WS_ROOT/bin/codex"
   ```
   `WS_ROOT` must be exported for the helper (`export WS_ROOT`).
7. **Cell invocation** (one case per run; run from the repo root; `FIREWORKS_API_KEY` exported;
   `MODE`, `CASE_ID`, and `CELL` from step 4):
   ```bash
   PATH="$WS_ROOT/bin:$PATH" \
   HOME="$WS_ROOT/home/$CELL" \
   CODEX_HOME="$WS_ROOT/codex-home/$CELL" \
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
     --case-ids "$CASE_ID" \
     --skills-mode "$MODE" \
     --skills-profile pygraphistry_core \
     --skills-delivery native \
     --codex-cwd "$WS_ROOT/workspace-$MODE" \
     --codex-models accounts/fireworks/models/deepseek-v4p1-flash-1214 \
     --grading deterministic \
     --timeout-s 600 \
     --max-workers 1 \
     --out "$WS_ROOT/out/$CELL"
   ```
   Repeat for each of the 12 cells in the order given under "Journey and cell order".
8. **Independent functional check — review and isolation required first, both modes**: before
   executing any generated code (ON or OFF), review the extracted block and confirm the isolation
   and preflight above succeeded; never execute unreviewed model output. Then:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 scripts/evals/gfql_functional_check.py \
     --rows "$WS_ROOT/out/on__gfql_0632_functional_tiny_index_explain/rows.jsonl" \
     --journey-dir "$WS_ROOT/cases" \
     --pygraphistry-path "$CLEAN"
   ```
   Expected ON stdout: `RESULT_COUNT: 1`, `USED_INDEX: True`, `STEPS_TYPE: list`; the OFF block in
   this run failed to parse (`SyntaxError`) before execution.
   Versions: Codex CLI 0.175.0, Python 3.12, Polars 1.42.0, graphistry 0.63.2
   (`2f1ec38303c5b42434ee87acc734236644d2fdce`).
