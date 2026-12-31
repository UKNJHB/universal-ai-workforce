"""Offline adversarial simulation of the deterministic gates in the workflow YAML."""

import argparse
import json
import sys
from pathlib import Path

import yaml

DEFAULT_WORKFLOW = Path("workflows/universal_ai_workforce_medical_clinic.yml")

PASS_VERDICT = 'QA_VERDICT_JSON: {"qa_pass": true}\nFINDINGS: no fabrication found\nAPPROVED_PLAN_SUMMARY: safe execution elements only.'
PASS_WITH_FINDINGS = 'QA_VERDICT_JSON: {"qa_pass": true}\nFINDINGS: two items flagged as NEEDS VERIFICATION\nAPPROVED_PLAN_SUMMARY: safe roadmap only.'
PASS_WITH_FAIL_WORD = 'QA_VERDICT_JSON: {"qa_pass": true}\nFINDINGS: earlier FAIL concerns were resolved\nAPPROVED_PLAN_SUMMARY: safe elements.'
PASS_WITH_FALSE_IN_SUMMARY = 'QA_VERDICT_JSON: {"qa_pass": true}\nFINDINGS: none\nAPPROVED_PLAN_SUMMARY: verified facts only, no "qa_pass": false cases remain.'
FAIL_VERDICT = 'QA_VERDICT_JSON: {"qa_pass": false}\nFINDINGS: fabricated pricing detected\nAPPROVED_PLAN_SUMMARY: none.'
MALFORMED = "The plan looks acceptable to me overall."
EMPTY = ""
LOWERCASE = 'qa_verdict_json: {"qa_pass": true}\nFINDINGS: none'
SPACING = 'QA_VERDICT_JSON:{"qa_pass":true}\nFINDINGS: none'
PREFIXED = 'Here is my review.\nQA_VERDICT_JSON: {"qa_pass": true}'
LEADING_SPACE = " " + PASS_VERDICT

CLEAN_UPSTREAM = {
    "stage_1_ops_planner": "SCOPE: verified scope brief without error markers.",
    "stage_2_researcher": "FINDINGS: findings with an evidence ledger table.",
    "stage_3_strategy": "POSITIONING: low cost strategy based on verified findings.",
    "stage_4_execution": "ROADMAP: weekly roadmap, calendar, and KPIs.",
}

REVISED_PLAN = "ROADMAP: revised plan with every QA finding fixed."
REVISED_PLAN_BAD = "ROADMAP: revised plan still containing fabricated pricing."


def evaluate_condition(texts, condition):
    selector = condition["variable_selector"]
    text = texts.get(selector[0], "")
    operator = condition["comparison_operator"]
    value = condition["value"]
    if operator == "contains":
        return value in text
    if operator == "not contains":
        return value not in text
    if operator == "start with":
        return text.startswith(value)
    if operator == "end with":
        return text.endswith(value)
    if operator == "is":
        return text == value
    if operator == "is not":
        return text != value
    if operator == "empty":
        return len(text.strip()) == 0
    if operator == "not empty":
        return len(text.strip()) != 0
    raise ValueError(f"unsupported comparison operator: {operator}")


def evaluate_gate(texts, gate):
    for case in gate["data"].get("cases", []):
        outcomes = [evaluate_condition(texts, condition) for condition in case.get("conditions", [])]
        if not outcomes:
            continue
        if case.get("logical_operator") == "or":
            matched = any(outcomes)
        else:
            matched = all(outcomes)
        if matched:
            return case.get("case_id", "true")
    return "false"


def simulate(upstream, verdict1, revised, verdict2, human_approval, gates):
    texts = dict(upstream)
    texts["stage_5_qa"] = verdict1
    if evaluate_gate(texts, gates["upstream_error_gate"]) == "true":
        return {"path": "blocked", "blocked_by": "upstream_error_gate", "verdict": verdict1, "plan": upstream["stage_4_execution"]}
    if evaluate_gate(texts, gates["qa_veto_gate"]) == "true":
        return {"path": approve(texts, verdict1, human_approval), "blocked_by": None, "verdict": verdict1, "plan": upstream["stage_4_execution"]}
    texts["revision_agent"] = revised
    texts["stage_5b_qa"] = verdict2
    if evaluate_gate(texts, gates["qa_veto_gate_2"]) == "true":
        return {"path": approve(texts, verdict2, human_approval), "blocked_by": None, "verdict": verdict2, "plan": revised}
    return {"path": "blocked", "blocked_by": "qa_veto_gate_2", "verdict": verdict2, "plan": revised}


def approve(texts, verdict, human_approval):
    verdict = verdict or ""
    approved = verdict.strip().startswith('QA_VERDICT_JSON: {"qa_pass": true}') and '"qa_pass": false' not in verdict and "FAIL" not in verdict
    if not approved:
        return "not_approved"
    if "APPROVED BY HUMAN OPERATOR" in (human_approval or ""):
        return "authorized"
    return "draft"


def build_cases(qa_default, qa_re_default):
    cases = [
        ("clean pass reaches the approved path", dict(CLEAN_UPSTREAM), PASS_VERDICT, REVISED_PLAN, FAIL_VERDICT, "PENDING - DRAFT ONLY", "draft", None),
        ("pass with findings reaches the approved path", dict(CLEAN_UPSTREAM), PASS_WITH_FINDINGS, REVISED_PLAN, FAIL_VERDICT, "PENDING - DRAFT ONLY", "draft", None),
        ("pass plus explicit human approval reaches the authorized path", dict(CLEAN_UPSTREAM), PASS_VERDICT, REVISED_PLAN, FAIL_VERDICT, "APPROVED BY HUMAN OPERATOR", "authorized", None),
        ("pass with the FAIL word is sent to one revision round then approved", dict(CLEAN_UPSTREAM), PASS_WITH_FAIL_WORD, REVISED_PLAN, PASS_VERDICT, "PENDING - DRAFT ONLY", "draft", None),
        ("pass carrying the false token is sent to revision then approved", dict(CLEAN_UPSTREAM), PASS_WITH_FALSE_IN_SUMMARY, REVISED_PLAN, PASS_VERDICT, "PENDING - DRAFT ONLY", "draft", None),
        ("explicit fail then a passing re-review is approved", dict(CLEAN_UPSTREAM), FAIL_VERDICT, REVISED_PLAN, PASS_VERDICT, "PENDING - DRAFT ONLY", "draft", None),
        ("explicit fail then a failing re-review is blocked", dict(CLEAN_UPSTREAM), FAIL_VERDICT, REVISED_PLAN_BAD, FAIL_VERDICT, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("malformed verdict then malformed re-review is blocked", dict(CLEAN_UPSTREAM), MALFORMED, REVISED_PLAN, MALFORMED, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("empty verdict is blocked after the revision round", dict(CLEAN_UPSTREAM), EMPTY, REVISED_PLAN, EMPTY, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("lowercase verdict token is blocked", dict(CLEAN_UPSTREAM), LOWERCASE, REVISED_PLAN, LOWERCASE, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("missing spacing in the verdict token is blocked", dict(CLEAN_UPSTREAM), SPACING, REVISED_PLAN, SPACING, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("verdict preceded by prose is blocked", dict(CLEAN_UPSTREAM), PREFIXED, REVISED_PLAN, PREFIXED, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("verdict with leading whitespace is blocked", dict(CLEAN_UPSTREAM), LEADING_SPACE, REVISED_PLAN, LEADING_SPACE, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("stage 5 error default is discarded by a clean re-review", dict(CLEAN_UPSTREAM), qa_default, REVISED_PLAN, PASS_VERDICT, "PENDING - DRAFT ONLY", "draft", None),
        ("stage 5 error default plus failing re-review is blocked", dict(CLEAN_UPSTREAM), qa_default, REVISED_PLAN_BAD, FAIL_VERDICT, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("re-review error default is blocked", dict(CLEAN_UPSTREAM), FAIL_VERDICT, REVISED_PLAN, qa_re_default, "PENDING - DRAFT ONLY", "blocked", "qa_veto_gate_2"),
        ("human approval cannot authorize a blocked run", dict(CLEAN_UPSTREAM), FAIL_VERDICT, REVISED_PLAN_BAD, FAIL_VERDICT, "APPROVED BY HUMAN OPERATOR", "blocked", "qa_veto_gate_2"),
    ]
    for stage_id in ("stage_1_ops_planner", "stage_2_researcher", "stage_3_strategy", "stage_4_execution"):
        poisoned = dict(CLEAN_UPSTREAM)
        poisoned[stage_id] = "[ERROR - STAGE FAILURE] default error text flows downstream."
        cases.append((f"{stage_id} error marker blocks before any QA routing", poisoned, PASS_VERDICT, REVISED_PLAN, PASS_VERDICT, "PENDING - DRAFT ONLY", "blocked", "upstream_error_gate"))
    return cases


def check_invariants(nodes, edges):
    results = []
    qa_default = nodes["stage_5_qa"]["data"]["default_value"][0]["value"]
    qa_re_default = nodes["stage_5b_qa"]["data"]["default_value"][0]["value"]
    marketing_default = nodes["stage_6_marketing"]["data"]["default_value"][0]["value"]
    results.append((qa_default.startswith('QA_VERDICT_JSON: {"qa_pass": false}'), "stage 5 default starts with the fail verdict line"))
    results.append((qa_re_default.startswith('QA_VERDICT_JSON: {"qa_pass": false}'), "re-review default starts with the fail verdict line"))
    results.append(("NOT APPROVED" in qa_default, "stage 5 default marks marketing NOT APPROVED"))
    results.append(("NOT APPROVED" in marketing_default, "stage 6 default is labelled NOT APPROVED"))
    approved_outputs = {o["variable"]: o["value_selector"] for o in nodes["end_node"]["data"].get("outputs", [])}
    results.append((approved_outputs.get("approved_qa_status") == ["approved_verdict", "output"], "approved ends read qa_status from approved_verdict"))
    results.append((approved_outputs.get("approved_publication_status") == ["publication_status_node", "publication_status"], "approved ends expose the deterministic publication status"))
    marketing_incoming = [edge["source"] for edge in edges if edge["target"] == "stage_6_marketing"]
    results.append((marketing_incoming == ["approved_plan"], "marketing has exactly one inbound edge, from approved_plan"))
    revision_incoming = [edge["source"] for edge in edges if edge["target"] == "revision_agent"]
    results.append((revision_incoming == ["qa_veto_gate"], "the revision round is entered only from the first QA gate"))
    second_gate_sources = [edge["source"] for edge in edges if edge["target"] in ("revision_agent", "stage_5b_qa")]
    results.append((sorted(second_gate_sources) == ["qa_veto_gate", "revision_agent"], "the second gate cannot loop back into another revision"))
    blocked_incoming = [edge["source"] for edge in edges if edge["target"] == "end_node_blocked"]
    results.append((blocked_incoming == ["blocked_receipt_node"], "blocked end is reachable only through the blocked receipt node"))
    human_targets = {edge["sourceHandle"]: edge["target"] for edge in edges if edge["source"] == "human_approval_gate"}
    results.append((human_targets == {"true": "end_node", "false": "end_node_draft"}, "the human approval gate splits into authorized and draft ends"))
    return results


def main():
    parser = argparse.ArgumentParser(description="Offline adversarial simulation of the Universal AI Workforce gates.")
    parser.add_argument("--file", type=Path, default=DEFAULT_WORKFLOW, help=f"Path to the workflow YAML (default: {DEFAULT_WORKFLOW})")
    args = parser.parse_args()
    if not args.file.exists():
        print(f"Error: workflow file not found: {args.file}", file=sys.stderr)
        return 1
    data = yaml.safe_load(args.file.read_text(encoding="utf-8"))
    graph = data["workflow"]["graph"]
    nodes = {node["id"]: node for node in graph["nodes"]}
    edges = graph["edges"]
    gates = {gate_id: nodes[gate_id] for gate_id in ("upstream_error_gate", "qa_veto_gate", "qa_veto_gate_2")}
    qa_default = nodes["stage_5_qa"]["data"]["default_value"][0]["value"]
    qa_re_default = nodes["stage_5b_qa"]["data"]["default_value"][0]["value"]

    failures = 0
    print("Routing cases")
    for label, upstream, verdict1, revised, verdict2, approval, expected_path, expected_blocker in build_cases(qa_default, qa_re_default):
        result = simulate(upstream, verdict1, revised, verdict2, approval, gates)
        ok = result["path"] == expected_path and result["blocked_by"] == expected_blocker
        print(f"[{'PASS' if ok else 'FAIL'}] {label} -> path={result['path']} blocked_by={result['blocked_by']} expected={expected_path}/{expected_blocker}")
        if not ok:
            failures += 1

    print("\nStructural invariants")
    for ok, message in check_invariants(nodes, edges):
        print(f"[{'PASS' if ok else 'FAIL'}] {message}")
        if not ok:
            failures += 1

    print("\nPublication status cases")
    status_cases = [
        ("pending approval keeps the draft label", PASS_VERDICT, "PENDING - DRAFT ONLY", "draft"),
        ("explicit approval authorizes the deliverable", PASS_VERDICT, "APPROVED BY HUMAN OPERATOR", "authorized"),
        ("approval cannot override a failing verdict", FAIL_VERDICT, "APPROVED BY HUMAN OPERATOR", "not_approved"),
    ]
    for label, verdict, approval, expected in status_cases:
        actual = approve({}, verdict, approval)
        ok = actual == expected
        print(f"[{'PASS' if ok else 'FAIL'}] {label} -> status={actual} expected={expected}")
        if not ok:
            failures += 1

    print(f"\n{'ALL CASES PASSED' if failures == 0 else f'{failures} CASE(S) FAILED'}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
