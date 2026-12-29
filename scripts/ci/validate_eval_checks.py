#!/usr/bin/env python3
"""Lightweight deterministic-grader regression controls for eval journeys.

Runs positive, adversarial-negative, and single-defect controls through
``grade_response()`` without a model call, network access, or a pygraphistry
install. Keeps the GFQL 0.63.2 journey checks honest as prompts/skills evolve.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.agent_eval_loop import grade_response  # noqa: E402

JOURNEY_0632 = ROOT / "evals" / "journeys" / "pygraphistry_gfql_0632_index_explain_v1.json"
HOLDOUT_ID = "gfql_0632_holdout_seeded_auto_boundary"

TEACH_TOKENS = (
    "gfql_index_all(",
    "gfql_explain(",
    "include_engine_plans",
    "set_call_mode(",
    "index_policy=",
    "report['steps']",
    ".show_indexes(",
    "strict='strict'",
    "GFQL_POLARS_CALL_MODE",
)

POSITIVES = {
    "gfql_0632_seeded_index_lifecycle": """```python
import graphistry
import polars as pl

nodes = pl.DataFrame({'id': list(range(60))})
edges = pl.DataFrame({'src': list(range(59)) + [59], 'dst': list(range(1, 60)) + [0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
query = "MATCH (p {id: 0})-[e]->(q) WHERE p.id = 0 RETURN q.id AS qid"
report = g.gfql_explain(query, engine='polars')
assert report['error'] is None
assert report['used_index'] is True
assert isinstance(report['steps'], list)
off = g.gfql_explain(query, engine='polars', index_policy='off')
assert off['error'] is None
assert off['used_index'] is False
assert off['decision_code'] == 'policy_off'
g2 = g.edges(edges.clone(), 'src', 'dst')
print(g2.show_indexes(engine='polars')[['name', 'valid', 'usable', 'reason']])
g2 = g2.drop_index().gfql_index_all(engine='polars')
```""",
    "gfql_0632_force_uncoverable_scan": """```python
import graphistry
import polars as pl

nodes = pl.DataFrame({'id': list(range(60))})
edges = pl.DataFrame({'src': list(range(59)) + [59], 'dst': list(range(1, 60)) + [0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
query = "MATCH (m {id: 0})-[*1..2]->(p) RETURN p.id AS pid"
report = g.gfql_explain(query, engine='polars', index_policy='force')
assert report['error'] is None
assert report['used_index'] is False
assert report['decision_code'] == 'not_index_coverable'
assert isinstance(report['steps'], list)
```""",
    "gfql_0632_explain_errors_privacy_plans": """```python
report = g.gfql_explain(query, engine='polars', include_engine_plans=True)
assert report['error'] is None
assert isinstance(report['steps'], list)
for step in report['engine_plans']:
    print(step['op'], step['elapsed_ms'])
print(report['total_ms'], report['collect_ms'])
```
The report is local-only; remote graph and shape calls do not return it. Invalid queries
are captured in report['error'] instead of raised. report['steps'] holds the per-step
trace. engine_plans, total_ms, and collect_ms appear only with plan capture and may be
empty for pandas/cuDF or eager indexed Polars queries. Plan text may expose paths or
filter values, so review before sharing.""",
    "gfql_0632_schema_call_strictness_auto": """```python
from graphistry.compute.gfql.lazy import set_call_mode

g.gfql("MATCH (p:Person) WHERE p.id = 0 RETURN p.id AS id", strict='strict')
set_call_mode('strict')
```
GFQL_POLARS_CALL_MODE=strict is the CI equivalent. The gfql strict keyword controls
absent label/property schema checks; set_call_mode controls off-engine whole-graph
analytic bridging. For Polars frames, engine='auto' tries Polars first and may fall
back to pandas on an unsupported query shape, while engine='polars' raises
NotImplementedError (fail fast).""",
    "gfql_0632_functional_tiny_index_explain": """```python
import graphistry
import polars as pl

nodes = pl.DataFrame({'id': list(range(60))})
edges = pl.DataFrame({'src': list(range(59)) + [59], 'dst': list(range(1, 60)) + [0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
query = "MATCH (p {id: 0})-[e]->(q) WHERE p.id = 0 RETURN q.id AS qid"
result = g.gfql(query, engine='polars')
report = g.gfql_explain(query, engine='polars')
assert report['error'] is None
assert report['used_index'] is True
assert isinstance(report['steps'], list)
print('RESULT_COUNT:', len(result._nodes))
print('USED_INDEX:', report['used_index'])
print('STEPS_TYPE:', type(report['steps']).__name__)
```""",
}

NEGATIVES = {
    "gfql_0632_seeded_index_lifecycle": """```python
query = "MATCH (m {id: 0})-[e]->(p) WHERE id = 0 RETURN p.id AS pid"
steps = g.gfql_explain(query, engine='polars').steps
```""",
    "gfql_0632_force_uncoverable_scan": """```python
report = g.gfql_explain("MATCH (m {id: 0})-[*1..2]->(p) RETURN p.id AS pid", index_policy='force')
assert report['used_index'] is True
```
force guarantees the index path.""",
    "gfql_0632_explain_errors_privacy_plans": """You can call gfql_explain(query, engine='polars') and mention include_engine_plans=True. It returns report['error'], report['steps'], engine_plans, total_ms, collect_ms; it is local-only and plan text may contain paths. remote calls don't return it.
```python
report = g.gfql_explain(query, engine='polars')
```""",
    "gfql_0632_schema_call_strictness_auto": """Use gfql(strict='strict') for schema checks and set_call_mode('strict') for analytics. GFQL_POLARS_CALL_MODE works too. auto may fall back to pandas; engine='polars' fails.
```python
g.gfql("MATCH (p) RETURN p.id AS id")
set_call_mode('strict')
```""",
    "gfql_0632_functional_tiny_index_explain": """```python
import graphistry
import polars as pl
nodes = pl.DataFrame({'id': list(range(60))})
edges = pl.DataFrame({'src': list(range(59)) + [59], 'dst': list(range(1, 60)) + [0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
query = "MATCH (m {id: 0})-[e]->(p) WHERE id = 0 RETURN p.id AS pid"
result = g.gfql(query, engine='polars')
report = g.gfql_explain(query, engine='polars')
print('RESULT_COUNT:', len(result._nodes))
print('USED_INDEX:', report['used_index'])
print('STEPS_TYPE:', type(report['steps']).__name__)
```""",
}


def detail_failed(detail: dict, key: str) -> bool:
    entries = detail.get(key) or []
    return any(not item.get("ok") for item in entries)


def main() -> int:
    errors: list[str] = []
    control_count = 0
    journey = json.loads(JOURNEY_0632.read_text(encoding="utf-8"))
    cases = {c["id"]: c for c in journey.get("cases", [])}

    if len(cases) != 6:
        errors.append(f"expected 6 cases, found {len(cases)}")
    if journey.get("holdout_case_ids") != [HOLDOUT_ID]:
        errors.append("holdout reservation changed")
    if not cases.get(HOLDOUT_ID, {}).get("holdout"):
        errors.append("holdout case missing holdout=true")
    if not any(c.get("functional", {}).get("enabled") for c in cases.values()):
        errors.append("functional case missing")

    seen: dict[str, str] = {}
    for path in sorted((ROOT / "evals" / "journeys").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for case in data.get("cases", []):
            cid = str(case.get("id"))
            if cid in seen:
                errors.append(f"duplicate case id {cid} in {seen[cid]} and {path}")
            seen[cid] = str(path)

    for cid, case in cases.items():
        prompt = case.get("prompt", "")
        leaked = [tok for tok in TEACH_TOKENS if tok in prompt]
        if leaked:
            errors.append(f"{cid}: prompt leaks answer tokens {leaked}")
        if "WHERE id" in prompt:
            errors.append(f"{cid}: prompt contains bare WHERE id")

    # Explicit output contract for the functional case.
    functional_prompt = cases["gfql_0632_functional_tiny_index_explain"]["prompt"]
    if "USED_INDEX: <report index-use flag>" not in functional_prompt:
        errors.append("functional prompt missing explicit 'USED_INDEX: ' separator contract")
    if cases["gfql_0632_functional_tiny_index_explain"]["functional"]["expect_output_contains"] != "USED_INDEX: True":
        errors.append("functional expectation must be 'USED_INDEX: True'")

    # Positive and negative polarity per development case.
    for cid, text in POSITIVES.items():
        ok, score, detail = grade_response(text, cases[cid]["checks"])
        if not (ok and score == 1.0):
            errors.append(f"{cid}: positive control failed score={score} detail={detail}")
    for cid, text in NEGATIVES.items():
        ok, score, detail = grade_response(text, cases[cid]["checks"])
        if ok:
            errors.append(f"{cid}: negative control unexpectedly passed score={score}")

    # Single-defect mutations must fail the intended check family.
    control_count += len(POSITIVES) + len(NEGATIVES)
    cid = "gfql_0632_force_uncoverable_scan"
    mutated = POSITIVES[cid].replace("assert report['used_index'] is False", "assert report['used_index'] is True", 1)
    ok, score, detail = grade_response(mutated, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_block_must_not_regex"):
        errors.append(f"{cid}: wrong truthful assertion mutation not rejected (score={score})")
    control_count += 1

    cid = "gfql_0632_seeded_index_lifecycle"
    mutated = POSITIVES[cid].replace("g2 = g2.drop_index().gfql_index_all(engine='polars')", "")
    ok, score, detail = grade_response(mutated, cases[cid]["checks"])
    if ok or not detail_failed(detail, "regex"):
        errors.append(f"{cid}: missing rebuild mutation not rejected (score={score})")
    control_count += 1

    cid = "gfql_0632_schema_call_strictness_auto"
    for label, extra in (
        ("schema_mode", "g.gfql(q, engine='polars', schema_mode='strict')"),
        ("register_call_mode", "graphistry.register(call_mode='strict')"),
        ("engines_kwarg", "g.gfql(q, engines=['polars'])"),
        ("gfql_call_mode", "g.gfql(q, engine='polars', call_mode='strict')"),
        ("graphistry_set_call_mode", "graphistry.set_call_mode('strict')"),
        ("wrong_env_var", "import os\nos.environ['GRAPHISTRY_CALL_MODE'] = 'strict'"),
    ):
        mutated = POSITIVES[cid].replace(
            "set_call_mode('strict')\n```",
            "set_call_mode('strict')\n" + extra + "\n```",
            1,
        )
        ok, score, detail = grade_response(mutated, cases[cid]["checks"])
        if ok or not detail_failed(detail, "python_block_must_not_regex"):
            errors.append(f"{cid}: invented-api mutation ({label}) not rejected (score={score})")
        control_count += 1

    cid = "gfql_0632_explain_errors_privacy_plans"
    mutated = POSITIVES[cid] + "\n```python\nprint(report['index_used'], report['trace'])\n```"
    ok, score, detail = grade_response(mutated, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_block_must_not_regex"):
        errors.append(f"{cid}: guessed report keys not rejected (score={score})")
    control_count += 1

    # Fabricated APIs and guessed report keys are guarded by actual code usage.
    cid = "gfql_0632_seeded_index_lifecycle"
    mutated = POSITIVES[cid].replace(
        "g2 = g2.drop_index().gfql_index_all(engine='polars')",
        "g2 = g2.drop_index().gfql_index_all(engine='polars')\ng2.build_standard_index(engine='polars')",
        1,
    )
    ok, score, detail = grade_response(mutated, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_block_must_not_regex"):
        errors.append(f"{cid}: invented build_standard_index not rejected (score={score})")
    control_count += 1

    cid = "gfql_0632_force_uncoverable_scan"
    mutated = POSITIVES[cid].replace(
        "assert isinstance(report['steps'], list)",
        "assert isinstance(report['steps'], list)\nprint(report.error)",
        1,
    )
    ok, score, detail = grade_response(mutated, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_block_must_not_regex"):
        errors.append(f"{cid}: report attribute guess not rejected (score={score})")
    control_count += 1

    # Corrective prose about invented APIs must not be rejected when actual code is clean.
    cid = "gfql_0632_schema_call_strictness_auto"
    prose = POSITIVES[cid] + (
        "\nFor clarity, never use schema_mode=, call_mode= on gfql(), engines=, "
        "graphistry.set_call_mode, or GRAPHISTRY_CALL_MODE; use strict='strict', "
        "set_call_mode('strict'), and GFQL_POLARS_CALL_MODE."
    )
    ok, score, detail = grade_response(prose, cases[cid]["checks"])
    if not (ok and score == 1.0):
        errors.append(f"{cid}: corrective prose rejected (score={score})")
    control_count += 1

    cid = "gfql_0632_explain_errors_privacy_plans"
    prose = POSITIVES[cid] + "\nDo not guess report['index_used'] or report.trace; inspect report['steps']."
    ok, score, detail = grade_response(prose, cases[cid]["checks"])
    if not (ok and score == 1.0):
        errors.append(f"{cid}: corrective prose rejected (score={score})")
    control_count += 1

    # Multi-block: the guard must scan every fenced python block, not only the first.
    cid = "gfql_0632_explain_errors_privacy_plans"
    multi = POSITIVES[cid] + "\n```python\nprint(report['trace'])\n```\n"
    ok, score, detail = grade_response(multi, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_block_must_not_regex"):
        errors.append(f"{cid}: second-block guessed key not rejected (score={score})")
    control_count += 1

    # Invalid regex must fail closed with a recorded error detail.
    bad_checks = {"python_block": True, "python_block_must_not_regex": ["("]}
    ok, score, detail = grade_response(POSITIVES["gfql_0632_force_uncoverable_scan"], bad_checks)
    entries = detail.get("python_block_must_not_regex") or []
    if ok or not entries or entries[0].get("error") is None:
        errors.append("invalid python_block_must_not_regex did not fail closed with error")
    control_count += 1

    # Bare WHERE id mutation must be rejected wherever aliases are required.
    for cid in ("gfql_0632_seeded_index_lifecycle", "gfql_0632_functional_tiny_index_explain"):
        mutated = POSITIVES[cid].replace("WHERE p.id = 0", "WHERE id = 0", 1)
        ok, score, detail = grade_response(mutated, cases[cid]["checks"])
        if ok or not detail_failed(detail, "must_not_regex"):
            errors.append(f"{cid}: bare WHERE id mutation not rejected (score={score})")
        control_count += 1

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"Eval check validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    print(
        "Validated GFQL 0.63.2 eval checks: "
        f"{len(POSITIVES)} positive, {len(NEGATIVES)} negative, "
        f"{control_count - len(POSITIVES) - len(NEGATIVES)} single-defect/guard controls."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
