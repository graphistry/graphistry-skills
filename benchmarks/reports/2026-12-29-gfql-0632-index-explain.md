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

- **Model / harness**: Codex CLI over the Fireworks AI provider (`fireworks-ai`), model
  `accounts/fireworks/models/deepseek-v4p1-flash-1214`, reasoning effort `low` for every cell.
- **Journey**: `pygraphistry_gfql_0632_index_explain_v1` — six cases: five development cases plus one
  reserved holdout (`gfql_0632_holdout_seeded_auto_boundary`) that was never used for tuning and was
  run last (one ON and one OFF cell). One serial run, 12 cells total (6 cases x 2 skills modes).
- **Prompt contract (identical both modes; exact suffix appended to every case prompt)**:
  > Constraints: reply inline with one fenced python code block and a brief explanation; do not execute code; do not create or modify files; you may read only the skill files provided in this workspace (if any) and nothing else; do not run other commands or access other paths.
- **Skills delivery (native copy)**: each cell ran in a read-only workspace containing either the eight
  `pygraphistry_core` skills (`.codex/skills/*`) or an empty `.codex/skills`, with a fresh empty `HOME`
  and `CODEX_HOME`. `codex debug prompt-input` confirmed the ON prompt lists the eight skills and the
  OFF prompt lists none; no OFF cell ran a command and ON cells read only provided skill files.
- **Isolation / permissions**: the per-cell Codex config selected a permission profile extending
  `:workspace` with `:root=deny`, `:minimal=read`, `:tmpdir=deny`, `:slash_tmp=deny`, stale
  `graphistry` site-packages denied, and only the exact workspace root readable; `shell_environment_policy`
  inherited `core` and excluded `FIREWORKS_API_KEY` and other secrets. A model-free probe confirmed
  host `/tmp`, host home, the repository checkout, and stale `graphistry` were unreadable while the
  workspace was readable and read-only. No importable `graphistry` package was available during
  generation (importing it yields an empty namespace with no version); the pinned 0.63.2 source tree
  was used only by the separate post-run functional check. The harness `--sandbox` flag was omitted by
  a private wrapper so the named permission profile governed model shell commands.
- **Environment**: read-only clean `graphistry==0.63.2` source tree (tag
  `2f1ec38303c5b42434ee87acc734236644d2fdce`); tree SHA-256 `8026759a…` identical before and after.
  Skills tree SHA-256 `17dafb0c…`, frozen journey SHA-256 `6e4e0e6b…`. Python 3.12, Polars 1.42.0 (CPU).
- **Grading**: deterministic `pass_bool` only. A separate post-run functional check (not part of
  `pass_bool`) executed the generated code for `gfql_0632_functional_tiny_index_explain` against the
  read-only 0.63.2 tree: ON executed clean (`RESULT_COUNT: 1`, `USED_INDEX: True`, `STEPS_TYPE: list`);
  OFF code failed on `SyntaxError` before execution.
- **No before/after causal claim**: the journey, checks, prompt constraint, isolation layout, and
  reasoning effort all changed during development of this pack, and an earlier diagnostic pilot used
  different settings (it is not reported here). This table is a single final snapshot, not evidence
  that any single change caused the difference.
- **Latency is a single observation**, not a performance claim.
- **Limits**: CPU only; deterministic grading only (no oracle/hybrid run); Codex's bundled system
  skills (`imagegen`, `openai-docs`, `skill-creator`, `skill-installer`) appear in both modes; the
  code-scoped fabricated-API checks cover fenced Python blocks only; six cases (one holdout pair) is a
  small sample.
