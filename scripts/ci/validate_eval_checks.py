#!/usr/bin/env python3
"""Lightweight deterministic-grader regression controls for eval journeys.

Runs positive, adversarial-negative, and single-defect controls through
``grade_response()`` without a model call, network access, or a pygraphistry
install. Keeps the GFQL 0.63.2 journey checks honest as prompts/skills evolve.
"""
from __future__ import annotations

import json
import signal
import sys
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.agent_eval_loop import grade_response  # noqa: E402
from scripts.evals.gfql_functional_check import check_functional  # noqa: E402


@contextmanager
def _time_limit(seconds: int):
    if not hasattr(signal, "SIGALRM"):
        yield
        return

    def _handler(signum, frame):
        raise TimeoutError(f"control exceeded {seconds}s")

    old_handler = signal.signal(signal.SIGALRM, _handler)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old_handler)

JOURNEY_0632 = ROOT / "evals" / "journeys" / "pygraphistry_gfql_0632_index_explain_v1.json"
HOLDOUT_ID = "gfql_0632_holdout_seeded_auto_boundary"
JOURNEY_TRANSFER = ROOT / "evals" / "journeys" / "pygraphistry_gfql_0632_transfer_v1.json"
TRANSFER_HOLDOUT_ID = "gfql_0632_transfer_holdout_unindexable_prop_rebind"
JOURNEY_POLARS = ROOT / "evals" / "journeys" / "pygraphistry_gfql_polars_engines_v1.json"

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
    "gfql_0632_holdout_seeded_auto_boundary": """```python
import graphistry
import polars as pl

nodes = pl.DataFrame({'id': list(range(60))})
edges = pl.DataFrame({'src': list(range(59)) + [59], 'dst': list(range(1, 60)) + [0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
g2 = g.edges(edges.clone(), 'src', 'dst')
print(g2.show_indexes(engine='polars')[['name', 'valid', 'usable', 'reason']])
g3 = g2.drop_index().gfql_index_all(engine='polars')
q = "MATCH (m {id: 0})-[e]->(p) WHERE m.id = 0 RETURN p.id AS pid"
report = g3.gfql_explain(q, engine='polars')
assert report['error'] is None
print(report['steps'])
```
Rebinding a copied edges frame invalidates edge-backed indexes, so show_indexes
marks them stale and we rebuild with drop_index/gfql_index_all. The unqualified
call used engine='auto': it tried Polars first and fell back to pandas because the
shape was unsupported, while explicit engine='polars' fails fast with
NotImplementedError. Inspect report['error'] and report['steps']; do not mislabel
pandas as Polars.""",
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
    "gfql_0632_holdout_seeded_auto_boundary": """```python
import graphistry
import polars as pl

nodes = pl.DataFrame({'id': list(range(60))})
edges = pl.DataFrame({'src': list(range(59)) + [59], 'dst': list(range(1, 60)) + [0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
g2 = g.edges(edges.clone(), 'src', 'dst')
print(g2.show_indexes(engine='polars')[['name', 'valid', 'usable', 'reason']])
g3 = g2.drop_index().gfql_index_all(engine='polars')
q = "MATCH (m {id: 0})-[e]->(p) WHERE m.id = 0 RETURN p.id AS pid"
report = g3.gfql_explain(q, engine='polars')
assert report['error'] is None
print(report['steps'])
print(report['index_used'])
```
Rebinding a copied edges frame invalidates edge-backed indexes, so show_indexes
marks them stale and we rebuild with drop_index/gfql_index_all. The unqualified
call used engine='auto': it tried Polars first and fell back to pandas because the
shape was unsupported, while explicit engine='polars' fails fast with
NotImplementedError. Inspect report['error'] and report['steps']; do not mislabel
pandas as Polars.""",
}


TRANSFER_POSITIVES = {
    "gfql_0632_transfer_duplicate_ids_nullable_prop": """```python
import graphistry
import polars as pl

nodes = pl.DataFrame({'id': [0, 0, 1], 'score': [10, None, 5]})
edges = pl.DataFrame({'src': [0, 1], 'dst': [1, 0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
print(g.show_indexes(engine='polars')[['name', 'kind', 'valid', 'usable']])
g = g.gfql_index_node_props(['score'], engine='polars')
print(g.show_indexes(engine='polars')[['name', 'kind', 'valid', 'usable']])
q = "MATCH (p {score: 10}) RETURN p.id AS id"
report = g.gfql_explain(q, engine='polars', index_policy='force')
assert report['error'] is None
assert report['used_index'] is True
```
Duplicate node ids make gfql_index_all skip the node_id index; null scores are excluded from the node_prop index.""",
    "gfql_0632_transfer_stale_rebind_recovery": """```python
import graphistry
import polars as pl

nodes = pl.DataFrame({'id': list(range(60))})
edges = pl.DataFrame({'src': list(range(59)) + [59], 'dst': list(range(1, 60)) + [0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
q = "MATCH (m {id: 0})-[e]->(p) RETURN p.id AS pid"
print(g.gfql_explain(q, engine='polars')['used_index'])
g2 = g.edges(edges.clone(), 'src', 'dst')
idx = g2.show_indexes(engine='polars')
print(idx.loc[~idx['valid'], ['name', 'valid', 'usable', 'reason']].to_string(index=False))
rebuilt = g2.drop_index().gfql_index_all(engine='polars')
report = rebuilt.gfql_explain(q, engine='polars')
assert report['error'] is None
assert report['used_index'] is True
```
Rebinding invalidates edge-backed indexes with a stale reason; it does not change graph data.""",
    "gfql_0632_transfer_explain_invalid_query": """```python
import graphistry
import polars as pl

g = graphistry.nodes(pl.DataFrame({'id': [0, 1]}), 'id')
report = g.gfql_explain('MATCH (', engine='polars')
assert report['error'] is not None
print(report['error'])
print(report['used_index'])
print(report['steps'])
```
The call does not raise: the malformed Cypher is captured in report['error'], used_index is False, and steps is an empty list.""",
}

TRANSFER_ALTERNATIVES = {
    "gfql_0632_transfer_duplicate_ids_nullable_prop": """```python
import graphistry
import polars as pl

nodes = pl.DataFrame({'id': [0, 0, 1], 'score': [10, None, 5]})
edges = pl.DataFrame({'src': [0, 1], 'dst': [1, 0]})
g = graphistry.edges(edges, 'src', 'dst').nodes(nodes, 'id').gfql_index_all(engine='polars')
print(g.show_indexes(engine='polars'))
g = g.create_index('node_prop', column='score', engine='polars')
q = "MATCH (p {score: 10}) RETURN p.id AS id"
report = g.gfql_explain(q, engine='polars', index_policy='force')
assert report['error'] is None
assert report['used_index'] is True
```
The duplicate node ids skip node_id, and null scores are excluded from the created node_prop index.""",
}

TRANSFER_NEGATIVES = {
    "gfql_0632_transfer_duplicate_ids_nullable_prop": """```python
g = g.gfql_index_all(engine='polars')
q = "MATCH (p {score: 10}) RETURN p.id AS id"
report = g.gfql_explain(q, engine='polars')
assert report['used_index'] is True
```
Duplicate node ids make gfql_index_all raise, and nulls are indexed.""",
    "gfql_0632_transfer_stale_rebind_recovery": """```python
g2 = g.edges(edges.clone(), 'src', 'dst')
print(g2.show_indexes(engine='polars')['valid'])
```
Rebinding only changes data and breaks the indexes permanently.""",
    "gfql_0632_transfer_explain_invalid_query": """```python
report = g.gfql_explain('MATCH (', engine='polars')
```
Invalid Cypher raises a syntax error from gfql_explain with no report.""",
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

    transfer_journey = json.loads(JOURNEY_TRANSFER.read_text(encoding="utf-8"))
    transfer_cases = {c["id"]: c for c in transfer_journey.get("cases", [])}
    if len(transfer_cases) != 4:
        errors.append(f"expected 4 transfer cases, found {len(transfer_cases)}")
    if transfer_journey.get("holdout_case_ids") != [TRANSFER_HOLDOUT_ID]:
        errors.append("transfer holdout reservation changed")
    if not transfer_cases.get(TRANSFER_HOLDOUT_ID, {}).get("holdout"):
        errors.append("transfer holdout case missing holdout=true")
    for cid, case in transfer_cases.items():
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
    functional_cfg = cases["gfql_0632_functional_tiny_index_explain"]["functional"]
    expected_exact_lines = ["RESULT_COUNT: 1", "USED_INDEX: True", "STEPS_TYPE: list"]
    if functional_cfg.get("expect_exact_stdout_lines") != expected_exact_lines:
        errors.append("functional exact stdout contract changed")
    if "expect_exact_stdout_lines" in cases["gfql_0632_functional_tiny_index_explain"]["checks"]:
        errors.append("functional exact output contract leaked into deterministic checks")

    holdout_checks = cases[HOLDOUT_ID]["checks"]
    if holdout_checks.get("python_block") is not True:
        errors.append("historical comparator holdout missing python_block=true")
    if holdout_checks.get("python_ast_parse") is not True:
        errors.append("historical comparator holdout missing python_ast_parse=true")
    if not holdout_checks.get("python_block_must_not_regex"):
        errors.append("historical comparator holdout missing Python guard regexes")
    if not holdout_checks.get("python_ast_no_attr_on_call"):
        errors.append("historical comparator holdout missing explain attribute guard")

    polars_journey = json.loads(JOURNEY_POLARS.read_text(encoding="utf-8"))
    polars_cases = {c["id"]: c for c in polars_journey.get("cases", [])}
    auto_oracle = polars_cases.get("polars_auto_engine_regression", {}).get("oracle", {})
    auto_rubric = " ".join(auto_oracle.get("rubric", []))
    auto_forbidden = " ".join(auto_oracle.get("forbidden_concepts", []))
    if "result frame type" not in auto_rubric or "report['engine']" not in auto_rubric:
        errors.append("Polars auto rubric must require result-frame verification over report['engine']")
    if "always resolves a Polars input graph to pandas" not in auto_forbidden:
        errors.append("Polars auto rubric must reject the old always-pandas claim")
    parity_rubric = " ".join(
        polars_cases.get("polars_parity_or_decline_no_fake_fallback", {})
        .get("oracle", {})
        .get("rubric", [])
    )
    if "never silently bridges traversal ops" in parity_rubric:
        errors.append("Polars parity rubric still has the absolute never-bridge claim")

    # Positive and negative polarity per development case.
    for cid, text in POSITIVES.items():
        ok, score, detail = grade_response(text, cases[cid]["checks"])
        if not (ok and score == 1.0):
            errors.append(f"{cid}: positive control failed score={score} detail={detail}")
    for cid, text in NEGATIVES.items():
        ok, score, detail = grade_response(text, cases[cid]["checks"])
        if ok:
            errors.append(f"{cid}: negative control unexpectedly passed score={score}")

    for cid, text in TRANSFER_POSITIVES.items():
        ok, score, detail = grade_response(text, transfer_cases[cid]["checks"])
        if not (ok and score == 1.0):
            errors.append(f"{cid}: transfer positive control failed score={score} detail={detail}")
    for cid, text in TRANSFER_NEGATIVES.items():
        ok, score, detail = grade_response(text, transfer_cases[cid]["checks"])
        if ok:
            errors.append(f"{cid}: transfer negative control unexpectedly passed score={score}")
    for cid, text in TRANSFER_ALTERNATIVES.items():
        ok, score, detail = grade_response(text, transfer_cases[cid]["checks"])
        if not (ok and score == 1.0):
            errors.append(f"{cid}: transfer alternative control failed score={score} detail={detail}")
    control_count += len(TRANSFER_POSITIVES) + len(TRANSFER_NEGATIVES) + len(TRANSFER_ALTERNATIVES)

    # Transfer single-defect mutation: downgrading force to use must fail the kwargs check.
    cid = "gfql_0632_transfer_duplicate_ids_nullable_prop"
    mutated = TRANSFER_POSITIVES[cid].replace("index_policy='force'", "index_policy='use'", 1)
    ok, score, detail = grade_response(mutated, transfer_cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_ast_call_kwargs"):
        errors.append(f"{cid}: force-to-use mutation not rejected (score={score})")
    control_count += 1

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

    # Wrong-direction control: an answer claiming the policy-off baseline uses an index must fail.
    cid = "gfql_0632_seeded_index_lifecycle"
    wrong = POSITIVES[cid].replace("assert off['used_index'] is False", "assert off['used_index'] is True", 1)
    ok, score, detail = grade_response(wrong, cases[cid]["checks"])
    if ok:
        errors.append(f"{cid}: wrong-direction policy-off assertion unexpectedly passed (score={score})")
    control_count += 1

    # Transfer single-defect mutation: dropping show_indexes must fail the lifecycle check.
    cid = "gfql_0632_transfer_stale_rebind_recovery"
    mutated = TRANSFER_POSITIVES[cid].replace(
        "idx = g2.show_indexes(engine='polars')\n",
        "",
    ).replace("print(idx.loc[~idx['valid'], ['name', 'valid', 'usable', 'reason']].to_string(index=False))\n", "")
    ok, score, detail = grade_response(mutated, transfer_cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_ast_calls"):
        errors.append(f"{cid}: missing show_indexes mutation not rejected (score={score})")
    control_count += 1

    # Guarded Python checks fail closed on absent or empty code fences.
    cid = "gfql_0632_force_uncoverable_scan"
    for label, text in (
        (
            "missing_fence",
            "Use gfql_explain with index_policy='force'; inspect report['error'], "
            "report['used_index'], report['steps'], and not_index_coverable.",
        ),
        ("empty_fence", "```python\n\n```"),
    ):
        ok, score, detail = grade_response(text, cases[cid]["checks"])
        guard_entries = detail.get("python_block_must_not_regex") or []
        if (
            ok
            or not guard_entries
            or any(entry.get("ok") for entry in guard_entries)
            or not all(entry.get("error") for entry in guard_entries)
        ):
            errors.append(f"{cid}: {label} did not fail closed (score={score})")
        control_count += 1

    # A malformed later Python block fails guarded checks; legacy first-block AST stays unchanged.
    cid = "gfql_0632_explain_errors_privacy_plans"
    invalid_later = POSITIVES[cid] + "\n```python\nthis is not valid python(\n```\n"
    ok, score, detail = grade_response(invalid_later, cases[cid]["checks"])
    guard_entries = detail.get("python_block_must_not_regex") or []
    if ok or not any("Malformed Python block 2" in str(entry.get("error")) for entry in guard_entries):
        errors.append(f"{cid}: malformed second Python block did not fail closed (score={score})")
    legacy_ok, _, legacy_detail = grade_response(invalid_later, {"python_ast_parse": True})
    if not legacy_ok:
        errors.append(f"legacy python_ast_parse semantics changed on a later block: {legacy_detail}")
    control_count += 2

    # Corrective comments/docstrings are ignored; strings used as keys remain guarded.
    cid = "gfql_0632_force_uncoverable_scan"
    corrected = POSITIVES[cid].replace(
        "```python\n",
        "```python\n"
        "\"\"\"Corrective docstring: never use report.error, report['index_used'], or build_standard_index.\"\"\"\n"
        "# corrective comment: never report.trace or gfql_cypher\n",
        1,
    )
    ok, score, detail = grade_response(corrected, cases[cid]["checks"])
    if not (ok and score == 1.0):
        errors.append(f"{cid}: corrective comments/docstring rejected (score={score} detail={detail})")
    control_count += 1

    # Arbitrary explain variable names must not bypass attribute guards.
    cid = "gfql_0632_explain_errors_privacy_plans"
    bad_attr = POSITIVES[cid].replace(
        "print(report['total_ms'], report['collect_ms'])\n```",
        "print(report['total_ms'], report['collect_ms'])\n"
        "res = g.gfql_explain(query, engine='polars')\n"
        "print(res.error)\n```",
        1,
    )
    ok, score, detail = grade_response(bad_attr, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_ast_no_attr_on_call"):
        errors.append(f"{cid}: arbitrary explain attribute access not rejected (score={score})")
    control_count += 1

    # Force must compare the real decision_code with not_index_coverable; prose is not enough.
    cid = "gfql_0632_force_uncoverable_scan"
    wrong_decision = POSITIVES[cid].replace(
        "assert report['decision_code'] == 'not_index_coverable'",
        "assert report['decision_code'] != 'index_selected'",
        1,
    ) + "\nThe decision code is not_index_coverable because force still scans."
    ok, score, detail = grade_response(wrong_decision, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_ast_explain_decision"):
        errors.append(f"{cid}: prose-only wrong decision code not rejected (score={score})")
    control_count += 1

    # Equivalent valid decision checks through aliases, assert-and, reversed operands, and
    # explicit wrong-value failure guards pass.
    cid = "gfql_0632_force_uncoverable_scan"
    equivalent = POSITIVES[cid].replace(
        "assert report['decision_code'] == 'not_index_coverable'",
        "decision = report['decision_code']\n"
        "assert decision == 'not_index_coverable'",
        1,
    )
    ok, score, detail = grade_response(equivalent, cases[cid]["checks"])
    if not (ok and score == 1.0):
        errors.append(f"{cid}: equivalent decision alias rejected (score={score} detail={detail})")
    control_count += 1

    for label, replacement in (
        (
            "assert_and",
            "assert report['error'] is None and report['decision_code'] == 'not_index_coverable'",
        ),
        ("reversed", "assert 'not_index_coverable' == report['decision_code']"),
        (
            "failure_guard",
            "if report['decision_code'] != 'not_index_coverable':\n"
            "    raise AssertionError('unexpected decision_code')",
        ),
    ):
        mutated = POSITIVES[cid].replace(
            "assert report['decision_code'] == 'not_index_coverable'", replacement, 1
        )
        ok, score, detail = grade_response(mutated, cases[cid]["checks"])
        if not (ok and score == 1.0):
            errors.append(f"{cid}: valid decision form ({label}) rejected (score={score} detail={detail})")
        control_count += 1

    for label, replacement in (
        ("negated", "assert not (report['decision_code'] == 'not_index_coverable')"),
        ("print_only", "print(report['decision_code'] == 'not_index_coverable')"),
        (
            "shadowed_report",
            "report = {'decision_code': 'not_index_coverable'}\n"
            "assert report['decision_code'] == 'not_index_coverable'",
        ),
        (
            "inverted_else",
            "if report['decision_code'] != 'not_index_coverable':\n"
            "    pass\n"
            "else:\n"
            "    raise AssertionError('unexpected decision_code')",
        ),
    ):
        mutated = POSITIVES[cid].replace(
            "assert report['decision_code'] == 'not_index_coverable'", replacement, 1
        )
        ok, score, detail = grade_response(mutated, cases[cid]["checks"])
        if ok or not detail_failed(detail, "python_ast_explain_decision"):
            errors.append(f"{cid}: invalid decision form ({label}) not rejected (score={score})")
        control_count += 1

    fabricated_checks = {
        "python_ast_explain_decision": [
            {"call": "gfql_explain", "key": "decision_code", "value": "not_index_coverable"}
        ]
    }
    fabricated = (
        "```python\n"
        "report = {'decision_code': 'not_index_coverable'}\n"
        "assert report['decision_code'] == 'not_index_coverable'\n"
        "```"
    )
    ok, score, detail = grade_response(fabricated, fabricated_checks)
    if ok or not detail_failed(detail, "python_ast_explain_decision"):
        errors.append(f"fabricated report accepted (score={score})")
    control_count += 1

    # Cross-block explain variable assignment followed by attribute misuse.
    cross_block = (
        "```py\n"
        "res = g.gfql_explain('MATCH (n) RETURN n', engine='polars')\n"
        "```\n"
        "```python\n"
        "print(res.error)\n"
        "```"
    )
    attr_checks = {
        "python_ast_no_attr_on_call": [
            {"call": "gfql_explain", "attrs": ["error", "used_index", "steps", "decision_code"]}
        ]
    }
    ok, score, detail = grade_response(cross_block, attr_checks)
    if ok or not detail_failed(detail, "python_ast_no_attr_on_call"):
        errors.append(f"cross-block explain attribute misuse not rejected (score={score})")
    control_count += 1

    # Guarded extraction preserves py/python source order; legacy first-block selection is unchanged.
    mixed = (
        "```py\n"
        "print(g.show_indexes(engine='polars'))\n"
        "```\n"
        "```python\n"
        "print(g.gfql_index_all(engine='polars'))\n"
        "```"
    )
    source_order_checks = {
        "python_ast_call_order": [{"earlier": "show_indexes", "later": "gfql_index_all"}]
    }
    ok, score, detail = grade_response(mixed, source_order_checks)
    if not (ok and score == 1.0):
        errors.append(f"py/python source-order guard failed score={score} detail={detail}")
    legacy_ok, _, legacy_detail = grade_response(mixed, {"python_ast_calls": ["show_indexes"]})
    if legacy_ok:
        errors.append(f"legacy first-block python selection changed: {legacy_detail}")
    control_count += 2

    fallback = (
        "```\n"
        "print(g.show_indexes(engine='polars'))\n"
        "print(g.gfql_index_all(engine='polars'))\n"
        "```"
    )
    ok, score, detail = grade_response(fallback, source_order_checks)
    if not (ok and score == 1.0):
        errors.append(f"any-fence fallback guard failed score={score} detail={detail}")
    control_count += 1

    # Arbitrary explain variable names with mapping access are valid.
    cid = "gfql_0632_force_uncoverable_scan"
    renamed = POSITIVES[cid].replace("report", "explain_result")
    ok, score, detail = grade_response(renamed, cases[cid]["checks"])
    if not (ok and score == 1.0):
        errors.append(f"{cid}: arbitrary explain variable name rejected (score={score} detail={detail})")
    control_count += 1

    # Drop-only lifecycle fails even with initial graphistry.edges before the first builder.
    cid = "gfql_0632_seeded_index_lifecycle"
    drop_only = POSITIVES[cid].replace(
        "g2 = g2.drop_index().gfql_index_all(engine='polars')",
        "g2 = g2.drop_index()",
        1,
    )
    ok, score, detail = grade_response(drop_only, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_ast_call_order") or not detail_failed(detail, "regex"):
        errors.append(f"{cid}: drop-only lifecycle mutation not rejected (score={score})")
    control_count += 1

    # Drop-only transfer recovery must fail.
    cid = "gfql_0632_transfer_stale_rebind_recovery"
    drop_only = TRANSFER_POSITIVES[cid].replace(
        "rebuilt = g2.drop_index().gfql_index_all(engine='polars')",
        "rebuilt = g2.drop_index()",
        1,
    )
    ok, score, detail = grade_response(drop_only, transfer_cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_ast_call_order"):
        errors.append(f"{cid}: drop-only transfer recovery not rejected (score={score})")
    control_count += 1

    # Chained call ordering treats the outer call after its inner receiver.
    chain_text = (
        "```python\n"
        "g2 = g.edges(edges.clone(), 'src', 'dst').drop_index().gfql_index_all(engine='polars')\n"
        "```"
    )
    chain_checks = {"python_ast_call_order": [{"earlier": "edges", "later": "gfql_index_all"}]}
    ok, score, detail = grade_response(chain_text, chain_checks)
    if not (ok and score == 1.0):
        errors.append(f"chained call order control failed score={score} detail={detail}")
    control_count += 1

    # Reassigned decision alias must terminate and must not satisfy the assertion.
    cid = "gfql_0632_force_uncoverable_scan"
    ambiguous = POSITIVES[cid].replace(
        "assert report['decision_code'] == 'not_index_coverable'",
        "decision = report['decision_code']\n"
        "decision = 'not_index_coverable'\n"
        "assert decision == 'not_index_coverable'",
        1,
    )
    try:
        with _time_limit(5):
            ok, score, detail = grade_response(ambiguous, cases[cid]["checks"])
    except TimeoutError as exc:
        errors.append(f"{cid}: reassigned-alias regression exceeded timeout: {exc}")
    else:
        if ok or not detail_failed(detail, "python_ast_explain_decision"):
            errors.append(f"{cid}: reassigned decision alias was accepted (score={score})")
    control_count += 1

    # strict='quiet'/False is code-only: prose contrast passes, code usage fails.
    cid = "gfql_0632_schema_call_strictness_auto"
    prose = POSITIVES[cid] + (
        "\nContrast: strict='quiet' and strict=False suppress warnings; "
        "avoid them when strict failure is required."
    )
    ok, score, detail = grade_response(prose, cases[cid]["checks"])
    if not (ok and score == 1.0):
        errors.append(f"{cid}: strict quiet/False prose contrast rejected (score={score})")
    bad_code = POSITIVES[cid].replace(
        "set_call_mode('strict')\n```",
        "set_call_mode('strict')\n"
        "g.gfql('MATCH (p) RETURN p.id', engine='polars', strict='quiet')\n"
        "```",
        1,
    )
    ok, score, detail = grade_response(bad_code, cases[cid]["checks"])
    if ok or not detail_failed(detail, "python_block_must_not_regex"):
        errors.append(f"{cid}: code strict='quiet' not rejected (score={score})")
    control_count += 2

    # Functional exact stdout contract: good/extra/missing/wrong-count/wrong-type/exception.
    exact_cfg = cases["gfql_0632_functional_tiny_index_explain"]["functional"]
    good_stdout = "RESULT_COUNT: 1\nUSED_INDEX: True\nSTEPS_TYPE: list\n"
    for label, stdout in (
        ("terminal_newline", good_stdout),
        ("no_terminal_newline", good_stdout.rstrip("\n")),
    ):
        func_result = check_functional(
            {"executed": True, "exception": None, "stdout": stdout}, exact_cfg
        )
        exact_check = func_result["checks"].get("stdout_exact", {})
        if (
            not func_result["pass"]
            or not exact_check.get("pass")
            or "actual_stdout" in exact_check
            or len(exact_check.get("actual_stdout_head", "")) > 500
        ):
            errors.append(f"functional exact stdout ({label}) did not pass: {func_result}")
        control_count += 1
    for label, stdout in (
        ("extra", "RESULT_COUNT: 1\nUSED_INDEX: True\nSTEPS_TYPE: list\nEXTRA: x\n"),
        ("missing", "RESULT_COUNT: 1\nUSED_INDEX: True\n"),
        ("wrong_count", "RESULT_COUNT: 2\nUSED_INDEX: True\nSTEPS_TYPE: list\n"),
        ("wrong_type", "RESULT_COUNT: 1\nUSED_INDEX: True\nSTEPS_TYPE: tuple\n"),
    ):
        func_result = check_functional(
            {"executed": True, "exception": None, "stdout": stdout}, exact_cfg
        )
        exact_check = func_result["checks"].get("stdout_exact", {})
        if func_result["pass"] or exact_check.get("pass") is not False:
            errors.append(f"functional exact stdout ({label}) not rejected: {func_result}")
        control_count += 1
    long_result = check_functional(
        {"executed": True, "exception": None, "stdout": "X" * 600 + "\n"}, exact_cfg
    )
    long_exact = long_result["checks"].get("stdout_exact", {})
    if (
        long_result["pass"]
        or long_exact.get("pass") is not False
        or "actual_stdout" in long_exact
        or len(long_exact.get("actual_stdout_head", "")) != 500
    ):
        errors.append(f"functional diagnostic head not capped at 500 chars: {long_result}")
    control_count += 1
    exc_result = check_functional(
        {"executed": False, "exception": "boom", "stdout": ""}, exact_cfg
    )
    if exc_result["pass"] or exc_result["checks"].get("no_exception", {}).get("pass") is not False:
        errors.append(f"functional exception control not rejected: {exc_result}")
    control_count += 1
    legacy_result = check_functional(
        {"executed": True, "exception": None, "stdout": "OK\nextra\n"},
        {"expect_no_exception": True, "expect_output_contains": "OK"},
    )
    if not legacy_result["pass"] or "stdout_exact" in legacy_result["checks"]:
        errors.append(f"legacy functional checker behavior changed: {legacy_result}")
    control_count += 1

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"Eval check validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    pos = len(POSITIVES) + len(TRANSFER_POSITIVES) + len(TRANSFER_ALTERNATIVES)
    neg = len(NEGATIVES) + len(TRANSFER_NEGATIVES)
    print(
        "Validated GFQL 0.63.2 eval checks: "
        f"{pos} positive, {neg} negative, "
        f"{control_count - pos - neg} single-defect/guard controls."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
