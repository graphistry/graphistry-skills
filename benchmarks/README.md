# Benchmarks

Checked-in benchmark artifacts for skills/eval regression tracking.

## Latest Checked-in Packs
- GFQL 0.63.2 index/explain pack (2026-12-29, `codex` Fireworks `deepseek-v4p1-flash-1214`, low effort, deterministic grading, clean `graphistry==0.63.2`):
  - Data: `data/2026-12-29-gfql-0632-index-explain`
  - Report: `reports/2026-12-29-gfql-0632-index-explain.md`
  - Skills ON: 100% pass (6/6), avg score 1.00; Skills OFF: 0% pass (0/6), avg score 0.58 — **+100pp**
  - Single serial 12-cell run: five iterated development cases plus one reserved holdout run last (never tuned); identical inline no-execution constraint both modes; native skill copy in read-only isolated workspaces; deterministic `pass_bool` only
  - Generation ran with no importable `graphistry` package (read-only skill workspace; isolated, configured `CODEX_HOME`); the read-only `graphistry==0.63.2` source tree was used only for the independent functional check
  - Separate functional execution check (not part of `pass_bool`): ON code ran clean under the read-only 0.63.2 tree (`RESULT_COUNT: 1`, `USED_INDEX: True`, `STEPS_TYPE: list`); OFF code failed on `SyntaxError` before execution
  - Environment/skill/journey SHA-256 verified before and after; 0 harness errors, 0 off-mode commands. Latency is a single observation, not a performance claim
  - Not comparable to earlier packs (different model, effort, journey, and deterministic-only grading); earlier diagnostic pilot used different checks/prompts/effort — no before/after causal claim. Full hashes, derivation, and portable replay recipe are in the report
  - **Historical pin:** the reported numbers and replay inputs are from `afc4684e77b8a7a42584227b48a5eb3c2e075ce6`; use that commit to replay this historical six-case pack because later grading/check hardening changes the journey inputs. The report and numbers are unchanged.
- Per-skill evals pack (2026-07-25, Claude **sonnet-5**, released `graphistry==0.58.0`):
  - Data: `data/2026-07-25-per-skill-evals`
  - Report: `reports/2026-07-25-per-skill-evals.md`
  - Skills ON: 100% pass (32/32), avg score 0.97, avg 18.9s; Skills OFF: 50.0% pass (16/32), avg score 0.80, avg 27.8s — **+50.0pp delta, 0 regressions**
  - Ran on Sonnet for cost; **not comparable** to the Opus-default packs below
  - Eight expectations were corrected against the installed library after seeing output (two were defects inherited from the source evals, incl. a `from_neo4j()` API that never existed); overfitting risk disclosed in the report
  - At 100% skills-on this pack is a regression harness, not a discriminator
  - Environment SHA-verified before and after; baseline isolation verified; 0 harness errors
- GFQL Polars engine pack (2026-07-25, Claude, verified-clean `graphistry==0.58.0`):
  - Data: `data/2026-07-25-gfql-polars-engines`
  - Report: `reports/2026-07-25-gfql-polars-engines.md`
  - Skills ON: 85.7% pass (6/7), avg score 0.94, avg 70.3s; Skills OFF: 85.7% pass (6/7), avg score 0.92, avg 102.1s — **0pp delta**; the difference is latency (~1.45x faster with skills)
  - **Not evidence of pass-rate improvement.** Kept as a regression harness for the Polars/Polars-GPU surface and as the record of two methodology findings
  - A first run of this pack reported +28.6pp and was **retracted**: an agent under evaluation edited the installed `graphistry/Engine.py` inside the eval venv mid-sweep, and every row ran after that patch. Environment now SHA-verified before and after
  - Claude only — the `codex` half was blocked by exhausted usage credits and is not represented
  - Environment-sensitive: a stale install collapses both arms; a source checkout on `PYTHONPATH` sends both to 100%. See the report's methodology section.
- GFQL expansion eval (2026-03-21, Claude):
  - Data: `data/2026-03-21-gfql-expansion`
  - Report: `reports/2026-03-21-gfql-expansion.md`
  - Skills ON: 82% pass (27/33), avg score 0.95
  - Includes functional execution testing (4/7 cases produce correct executable code)
- REST phase2 full sweep (2026-03-07):
  - Data: `data/2026-03-07-rest-phase2-full-sweep`
  - Report: `reports/2026-03-07-rest-phase2-full-sweep.md`
  - Skills ON: 90.9% pass (30/33), Skills OFF: 27.3% pass (9/33), **+63.6pp delta**
- REST gapfix final sweep (2026-03-07):
  - Data: `data/2026-03-07-rest-gapfix-final-sweep`
  - Report: `reports/2026-03-07-rest-gapfix-final-sweep.md`
  - Skills ON: 92.3% pass (24/26), Skills OFF: 30.8% pass (8/26), **+61.5pp delta**
- REST skills optimization sweep (2026-03-07):
  - Data: `data/2026-03-07-rest-skills-optimization-sweep`
  - Report: `reports/2026-03-07-rest-skills-optimization-sweep.md`
  - Skills ON: 95% pass (19/20), Skills OFF: 35% pass (7/20), **+60pp delta**
- Baseline isolation sweep (2026-03-01):
  - Data: `data/2026-03-01-baseline-isolation-sweep`
  - Report: `reports/2026-03-01-baseline-isolation-sweep.md`
  - Skills ON: 91% pass (51/56), Skills OFF: 52% pass (29/56), **+39pp delta**
- Post-cleanup full sweep (2026-02-23, had baseline contamination):
  - Data: `data/2026-02-23-postcleanup-fullsweep`
  - Report: `reports/2026-02-23-postcleanup-fullsweep.md`
- Codex effort A/B (`gpt-5.3-codex`, high vs medium):
  - Data: `data/2026-02-23-codex-effort-ab`
  - Report: `reports/2026-02-23-codex-effort-ab.md`

## Data Contents
- `data/*/combined_metrics.json`: normalized aggregate metrics (public-safe; source paths redacted)
- `reports/*.md`: rendered scorecards derived from benchmark runs (public-safe)
- `data/*scenario-coverage*.json`: scenario metadata coverage audits

## Notes
- Keep only benchmark packs tied to current docs claims and release decisions.
- Avoid checking in experiment packs that do not materially improve quality/speed claims.
- Keep raw run artifacts local/private (`rows.jsonl`, `manifest.json`, `otel_ids.json`, run logs, and traces).
