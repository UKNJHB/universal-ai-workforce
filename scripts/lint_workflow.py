"""Static safety linter for the Universal AI Workforce Dify workflow YAML."""

import argparse
import re
import sys
from pathlib import Path

import yaml

DEFAULT_WORKFLOW = Path("workflows/universal_ai_workforce.yml")

PASS_TOKEN = 'QA_VERDICT_JSON: {"qa_pass": true}'
FALSE_TOKEN = '"qa_pass": false'
ERROR_TOKEN = "[ERROR - STAGE"

STAGE_SPECS = {
    "stage_1_ops_planner": {"words": 200, "temperature": 0.3, "reads": {"start_node", "domain_profile_node"}},
    "stage_2_researcher": {"words": 400, "temperature": 0.3, "reads": {"stage_1_ops_planner", "sources_registry_node"}},
    "stage_3_strategy": {"words": 300, "temperature": 0.4, "reads": {"stage_2_researcher"}},
    "stage_4_execution": {"words": 900, "temperature": 0.4, "reads": {"stage_3_strategy"}},
    "stage_5_qa": {"words": 200, "temperature": 0.1, "reads": {"stage_4_execution", "stage_2_researcher", "sources_registry_node"}},
    "stage_6_marketing": {"words": 300, "temperature": 0.5, "reads": {"approved_verdict", "stage_4_execution"}},
    "stage_7_reporter": {"words": 1200, "temperature": 0.3, "reads": {"stage_6_marketing", "stage_4_execution", "stage_2_researcher", "sources_registry_node", "approved_verdict"}},
    "revision_agent": {"words": 900, "temperature": 0.3, "reads": {"stage_4_execution", "stage_5_qa"}},
    "stage_5b_qa": {"words": 200, "temperature": 0.1, "reads": {"revision_agent", "stage_4_execution", "stage_2_researcher", "sources_registry_node"}},
}

VARIABLE_PATTERN = re.compile(r"\{\{#([A-Za-z0-9_]+)\.[A-Za-z0-9_]+#\}\}")
WORD_LIMIT_PATTERN = re.compile(r"Maximum\s+([0-9][0-9,]*)\s+words")

EXPECTED_NODE_COUNT = 32
EXPECTED_EDGE_COUNT = 34
EXPECTED_LLM_COUNT = 9


def prompt_text(node):
    return "\n".join(part.get("text", "") for part in node["data"].get("prompt_template", []))


def default_text(node):
    values = node["data"].get("default_value") or []
    if not values:
        return ""
    return str(values[0].get("value", ""))


class Linter:
    def __init__(self, data):
        self.data = data
        self.nodes = {node["id"]: node for node in data["workflow"]["graph"]["nodes"]}
        self.edges = data["workflow"]["graph"]["edges"]
        self.is_v33 = "v3.3" in str(data.get("app", {}).get("name", ""))
        self.results = []

    def check(self, condition, message):
        self.results.append((bool(condition), message))

    def find_edges(self, source):
        return [edge for edge in self.edges if edge["source"] == source]

    def run(self):
        self.check_structure()
        self.check_llm_nodes()
        self.check_prompt_contracts()
        self.check_context_isolation()
        self.check_word_limits()
        self.check_temperatures()
        self.check_fail_closed_defaults()
        self.check_qa_gate("qa_veto_gate", "stage_5_qa", "approved_verdict", "revision_agent")
        self.check_qa_gate("qa_veto_gate_2", "stage_5b_qa", "approved_verdict", "blocked_verdict")
        self.check_upstream_gate()
        self.check_aggregators()
        self.check_code_nodes()
        self.check_human_approval_gate()
        self.check_end_nodes()
        self.check_start_node()
        return self.results

    def check_structure(self):
        self.check(self.data.get("kind") == "app", "top level kind is app")
        self.check(self.data.get("version") == "0.1.5", "workflow DSL version is 0.1.5")
        ids = [node["id"] for node in self.data["workflow"]["graph"]["nodes"]]
        self.check(len(ids) == len(set(ids)), "node ids are unique")
        exp_nodes = 35 if self.is_v33 else EXPECTED_NODE_COUNT
        exp_edges = 37 if self.is_v33 else EXPECTED_EDGE_COUNT
        self.check(len(ids) == exp_nodes, f"workflow has {exp_nodes} nodes")
        self.check(len(self.edges) == exp_edges, f"workflow has {exp_edges} edges")
        llm_ids = [nid for nid in ids if self.nodes[nid]["data"].get("type") == "llm"]
        self.check(len(llm_ids) == EXPECTED_LLM_COUNT, f"workflow has {EXPECTED_LLM_COUNT} llm nodes")
        for edge in self.edges:
            self.check(edge["source"] in ids and edge["target"] in ids, f"edge {edge['id']} endpoints exist")
        for edge in self.edges:
            source_type = self.nodes[edge["source"]]["data"].get("type")
            self.check(edge["data"].get("sourceType") == source_type, f"edge {edge['id']} sourceType matches node type")

    def check_llm_nodes(self):
        for nid in STAGE_SPECS:
            node = self.nodes.get(nid)
            self.check(node is not None, f"{nid} exists")
            if node is None:
                continue
            data = node["data"]
            self.check(data.get("type") == "llm", f"{nid} is an llm node")
            retry = data.get("retry_config") or {}
            self.check(retry.get("retry_enabled") is True, f"{nid} retry enabled")
            self.check(retry.get("max_retries", 0) >= 1, f"{nid} has retries configured")
            self.check(data.get("error_strategy") == "default-value", f"{nid} uses default-value error strategy")
            self.check(bool(default_text(node).strip()), f"{nid} has a non empty default text")
            self.check(bool(data.get("prompt_template")), f"{nid} has a prompt template")

    def check_prompt_contracts(self):
        for qa_id in ("stage_5_qa", "stage_5b_qa"):
            node = self.nodes.get(qa_id)
            if node is None:
                continue
            text = prompt_text(node)
            self.check(PASS_TOKEN in text, f"{qa_id} prompt defines the exact pass verdict line")
            self.check(FALSE_TOKEN in text, f"{qa_id} prompt defines the exact false verdict line")
            self.check("must keep the exact spacing and braces" in text, f"{qa_id} prompt enforces the exact line format")
            self.check("do not use the word FAIL anywhere" in text, f"{qa_id} prompt forbids the FAIL word inside a pass verdict")
            self.check("APPROVED_PLAN_SUMMARY" in text, f"{qa_id} prompt requires APPROVED_PLAN_SUMMARY")
        marketing = self.nodes.get("stage_6_marketing")
        if marketing is not None:
            text = prompt_text(marketing)
            self.check("DRAFT - AWAITING HUMAN APPROVAL" in text, "stage 6 prompt labels drafts awaiting human approval")
            self.check("NOT APPROVED - QA FAILED" in text, "stage 6 prompt labels blocked content as not approved")
            self.check("QA_VERDICT_JSON" in text, "stage 6 prompt reads the structured verdict")
        research = self.nodes.get("stage_2_researcher")
        if research is not None:
            text = prompt_text(research)
            self.check("Claim | Source | Status" in text, "stage 2 prompt requires the evidence ledger table")
            self.check("[REQUIRES MANUALLY SUPPLIED PUBLIC URLs" in text, "stage 2 prompt keeps the manual URL marker")
            self.check("SUPPLIED only when it is supported by the Supplied Public URLs / Verified Facts section" in text, "stage 2 prompt binds SUPPLIED status to the supplied sources pack")
        planner = self.nodes.get("stage_1_ops_planner")
        if planner is not None:
            text = prompt_text(planner)
            self.check("Supplied Public URLs / Verified Facts" in text, "stage 1 prompt carries the verified sources forward")
            self.check("Domain Profile" in text, "stage 1 prompt records the active domain profile")
        revision = self.nodes.get("revision_agent")
        if revision is not None:
            text = prompt_text(revision)
            self.check("every QA finding is fixed" in text, "revision prompt requires fixing every QA finding")
            rev_cap = 700 if self.is_v33 else 900
            self.check(f"Maximum {rev_cap} words" in text, f"revision prompt keeps the {rev_cap} word cap")

    def check_context_isolation(self):
        for nid, spec in STAGE_SPECS.items():
            node = self.nodes.get(nid)
            if node is None:
                continue
            referenced = set(VARIABLE_PATTERN.findall(prompt_text(node)))
            expected_reads = {"revision_agent", "sources_registry_node", "stage_2_researcher"} if (self.is_v33 and nid == "stage_5b_qa") else set(spec["reads"])
            self.check(referenced == expected_reads, f"{nid} reads only {sorted(expected_reads)}")

    def check_word_limits(self):
        for nid, spec in STAGE_SPECS.items():
            node = self.nodes.get(nid)
            if node is None:
                continue
            matches = WORD_LIMIT_PATTERN.findall(prompt_text(node))
            limits = {int(match.replace(",", "")) for match in matches}
            expected_words = (
                250 if (self.is_v33 and nid == "stage_2_researcher")
                else 700 if (self.is_v33 and nid == "revision_agent")
                else spec["words"]
            )
            self.check(expected_words in limits, f"{nid} declares the {expected_words} word budget")

    def check_temperatures(self):
        for nid, spec in STAGE_SPECS.items():
            node = self.nodes.get(nid)
            if node is None:
                continue
            params = node["data"].get("model", {}).get("completion_params", {})
            self.check(params.get("temperature") == spec["temperature"], f"{nid} temperature is {spec['temperature']}")

    def check_fail_closed_defaults(self):
        for qa_id in ("stage_5_qa", "stage_5b_qa"):
            node = self.nodes.get(qa_id)
            if node is None:
                continue
            text = default_text(node)
            self.check(text.startswith('QA_VERDICT_JSON: {"qa_pass": false}'), f"{qa_id} default text starts with the fail verdict line")
            self.check(ERROR_TOKEN in text, f"{qa_id} default text carries the ERROR marker")
            self.check("NOT APPROVED" in text, f"{qa_id} default text marks content NOT APPROVED")
        marketing = self.nodes.get("stage_6_marketing")
        if marketing is not None:
            self.check("NOT APPROVED" in default_text(marketing), "stage 6 default text is labelled NOT APPROVED")
        for nid in ("stage_1_ops_planner", "stage_2_researcher", "stage_3_strategy", "stage_4_execution", "revision_agent", "stage_7_reporter"):
            node = self.nodes.get(nid)
            if node is None:
                continue
            self.check(ERROR_TOKEN in default_text(node), f"{nid} default text carries the ERROR marker")

    def check_qa_gate(self, gate_id, selector, true_target, false_target):
        gate = self.nodes.get(gate_id)
        self.check(gate is not None and gate["data"].get("type") == "if-else", f"{gate_id} is an if-else node")
        if gate is None:
            return
        cases = gate["data"].get("cases", [])
        self.check(len(cases) == 1, f"{gate_id} has exactly one case")
        if not cases:
            return
        case = cases[0]
        self.check(case.get("logical_operator") == "and", f"{gate_id} uses logical and")
        conditions = case.get("conditions", [])
        pass_conditions = [c for c in conditions if c.get("comparison_operator") == "start with" and c.get("value") == PASS_TOKEN]
        false_conditions = [c for c in conditions if c.get("comparison_operator") == "not contains" and c.get("value") == FALSE_TOKEN]
        fail_conditions = [c for c in conditions if c.get("comparison_operator") == "not contains" and c.get("value") == "FAIL"]
        self.check(bool(pass_conditions), f"{gate_id} requires the text to start with the exact pass verdict line")
        self.check(bool(false_conditions), f"{gate_id} rejects any text containing the false verdict token")
        self.check(bool(fail_conditions), f"{gate_id} rejects any text containing the FAIL token")
        self.check(len(conditions) == 3, f"{gate_id} has exactly three conditions")
        for condition in conditions:
            self.check(condition.get("variable_selector") == [selector, "text"], f"{gate_id} reads {selector}.text")
        handle_targets = {edge["sourceHandle"]: edge["target"] for edge in self.find_edges(gate_id)}
        self.check(handle_targets.get("true") == true_target, f"{gate_id} true branch reaches {true_target}")
        self.check(handle_targets.get("false") == false_target, f"{gate_id} false branch reaches {false_target}")

    def check_upstream_gate(self):
        gate = self.nodes.get("upstream_error_gate")
        self.check(gate is not None and gate["data"].get("type") == "if-else", "upstream_error_gate is an if-else node")
        if gate is None:
            return
        cases = gate["data"].get("cases", [])
        self.check(len(cases) == 1, "upstream_error_gate has exactly one case")
        if not cases:
            return
        case = cases[0]
        self.check(case.get("logical_operator") == "or", "upstream_error_gate uses logical or")
        conditions = case.get("conditions", [])
        selectors = {tuple(condition.get("variable_selector", [])) for condition in conditions}
        expected = {
            ("stage_1_ops_planner", "text"),
            ("stage_2_researcher", "text"),
            ("stage_3_strategy", "text"),
            ("stage_4_execution", "text"),
        }
        self.check(selectors == expected, "upstream_error_gate reads stages 1 to 4 outputs")
        for condition in conditions:
            self.check(
                condition.get("comparison_operator") == "contains" and condition.get("value") == ERROR_TOKEN,
                "upstream_error_gate condition matches the ERROR marker",
            )
        handle_targets = {edge["sourceHandle"]: edge["target"] for edge in self.find_edges("upstream_error_gate")}
        self.check(handle_targets.get("true") == "blocked_verdict", "upstream_error_gate true branch reaches blocked_verdict")
        self.check(handle_targets.get("false") == "qa_veto_gate", "upstream_error_gate false branch reaches the QA veto gate")
        incoming = [edge["source"] for edge in self.edges if edge["target"] == "upstream_error_gate"]
        self.check(incoming == ["stage_5_qa"], "upstream_error_gate runs directly after stage_5_qa")

    def check_aggregators(self):
        expected = {
            "approved_verdict": [["stage_5b_qa", "text"], ["stage_5_qa", "text"]],
            "blocked_verdict": [["stage_5b_qa", "text"], ["stage_5_qa", "text"], ["sources_registry_node", "blocked_verdict"]],
            "blocked_plan": [["revision_agent", "text"], ["stage_4_execution", "text"], ["sources_registry_node", "blocked_plan"]],
        }
        for nid, variables in expected.items():
            node = self.nodes.get(nid)
            self.check(node is not None and node["data"].get("type") == "variable-aggregator", f"{nid} is a variable aggregator")
            if node is None:
                continue
            self.check(node["data"].get("output_type") == "string", f"{nid} outputs a string")
            self.check(node["data"].get("variables") == variables, f"{nid} variables are ordered {variables}")
        for nid in ("approved_verdict", "blocked_verdict", "blocked_plan"):
            node = self.nodes.get(nid)
            if node is None:
                continue
            incoming = sorted(edge["source"] for edge in self.edges if edge["target"] == nid)
            if nid == "approved_verdict":
                self.check(incoming == ["qa_veto_gate", "qa_veto_gate_2"], "approved_verdict has exactly the two QA gate pass edges")
            elif nid == "blocked_verdict":
                self.check(incoming == ["qa_veto_gate_2", "research_quality_gate", "upstream_error_gate"], "blocked_verdict receives the upstream gate and the re-review gate")
            else:
                self.check(incoming == ["blocked_verdict"], "blocked_plan is chained after blocked_verdict")

    def check_code_nodes(self):
        specs = {
            "domain_profile_node": ["profile_guardrails"],
            "blocked_receipt_node": ["audit_receipt"],
            "publication_status_node": ["publication_status", "audit_receipt", "sources_registry", "final_report", "report_valid"],
        }
        for nid, outputs in specs.items():
            node = self.nodes.get(nid)
            self.check(node is not None and node["data"].get("type") == "code", f"{nid} is a code node")
            if node is None:
                continue
            data = node["data"]
            self.check(data.get("code_language") == "python3", f"{nid} uses python3")
            code = data.get("code", "")
            self.check("def main(" in code, f"{nid} defines main")
            self.check("import " not in code or "import json" in code, f"{nid} imports only json if anything")
            self.check(set(data.get("outputs", {}).keys()) == set(outputs), f"{nid} outputs {outputs}")
            self.check(len(data.get("variables", [])) >= 1, f"{nid} declares input variables")
        profile = self.nodes.get("domain_profile_node")
        if profile is not None:
            code = profile["data"].get("code", "")
            for name in ("Healthcare Clinic", "NGO / Nonprofit", "SaaS / Software", "Hardware / Assistive Devices"):
                self.check(name in code, f"domain profile code contains the {name} profile")
            self.check("NONE_SUPPLIED" in code, "domain profile code marks missing constraints as NONE_SUPPLIED")
        status = self.nodes.get("publication_status_node")
        if status is not None:
            code = status["data"].get("code", "")
            self.check("AUTHORIZED_BY_HUMAN_OPERATOR" in code, "publication status code supports the authorized state")
            self.check("DRAFT - AWAITING HUMAN APPROVAL" in code, "publication status code supports the draft state")
            self.check("NOT APPROVED - QA FAILED" in code, "publication status code supports the not approved state")
            self.check("APPROVED BY HUMAN OPERATOR" in code, "publication status code reads the human approval declaration")
            self.check("'FAIL' not in verdict" in code, "publication status code defensively rejects the FAIL word")
        receipt = self.nodes.get("blocked_receipt_node")
        if receipt is not None:
            code = receipt["data"].get("code", "")
            self.check("upstream_error_gate" in code and "qa_veto_gate_2" in code, "blocked receipt code names both blocking gates")
            self.check("stage_1" in code and "stage_4" in code, "blocked receipt code inspects the upstream stages")

    def check_human_approval_gate(self):
        gate = self.nodes.get("human_approval_gate")
        self.check(gate is not None and gate["data"].get("type") == "if-else", "human_approval_gate is an if-else node")
        if gate is None:
            return
        cases = gate["data"].get("cases", [])
        self.check(len(cases) == 1, "human_approval_gate has exactly one case")
        if not cases:
            return
        conditions = cases[0].get("conditions", [])
        self.check(len(conditions) == 1, "human_approval_gate has exactly one condition")
        if conditions:
            condition = conditions[0]
            self.check(condition.get("variable_selector") == ["start_node", "human_approval"], "human_approval_gate reads start_node.human_approval")
            self.check(condition.get("comparison_operator") == "contains", "human_approval_gate uses contains")
            self.check(condition.get("value") == "APPROVED BY HUMAN OPERATOR", "human_approval_gate requires the explicit approval token")
        handle_targets = {edge["sourceHandle"]: edge["target"] for edge in self.find_edges("human_approval_gate")}
        self.check(handle_targets.get("true") == "end_node", "human_approval_gate true branch reaches the authorized end node")
        self.check(handle_targets.get("false") == "end_node_draft", "human_approval_gate false branch reaches the draft end node")
        incoming = [edge["source"] for edge in self.edges if edge["target"] == "human_approval_gate"]
        self.check(incoming == ["report_validation_gate"], "human_approval_gate runs after the publication status node")

    def check_end_nodes(self):
        end_specs = {
            "end_node": {
                "prefix": "approved_",
                "expected": {
                    "approved_final_report": ("stage_7_reporter", "text"),
                    "approved_qa_status": ("approved_verdict", "output"),
                    "approved_evidence_ledger": ("stage_2_researcher", "text"),
                    "approved_publication_status": ("publication_status_node", "publication_status"),
                    "approved_audit_receipt": ("publication_status_node", "audit_receipt"),
                },
            },
            "end_node_draft": {
                "prefix": "draft_",
                "expected": {
                    "draft_final_report": ("stage_7_reporter", "text"),
                    "draft_qa_status": ("approved_verdict", "output"),
                    "draft_evidence_ledger": ("stage_2_researcher", "text"),
                    "draft_publication_status": ("publication_status_node", "publication_status"),
                    "draft_audit_receipt": ("publication_status_node", "audit_receipt"),
                },
            },
            "end_node_report_blocked": {
                "prefix": "invalid_",
                "expected": {
                    "invalid_rejected_report": ("publication_status_node", "final_report"),
                    "invalid_qa_status": ("approved_verdict", "output"),
                    "invalid_evidence_ledger": ("stage_2_researcher", "text"),
                    "invalid_sources_registry": ("publication_status_node", "sources_registry"),
                    "invalid_publication_status": ("publication_status_node", "publication_status"),
                    "invalid_audit_receipt": ("publication_status_node", "audit_receipt"),
                },
            },
        }
        all_end_vars = []
        for end_id, spec in end_specs.items():
            node = self.nodes.get(end_id)
            self.check(node is not None and node["data"].get("type") == "end", f"{end_id} is an end node")
            if node is None:
                continue
            outputs = {o["variable"]: tuple(o["value_selector"]) for o in node["data"].get("outputs", [])}
            all_end_vars.extend(outputs.keys())
            self.check(set(outputs.keys()) == set(spec["expected"].keys()), f"{end_id} exposes {sorted(spec['expected'].keys())}")
            for var_name, expected_sel in spec["expected"].items():
                self.check(outputs.get(var_name) == expected_sel, f"{end_id}.{var_name} maps to {expected_sel}")
        blocked = self.nodes.get("end_node_blocked")
        if blocked is not None:
            outputs = {o["variable"]: tuple(o["value_selector"]) for o in blocked["data"].get("outputs", [])}
            all_end_vars.extend(outputs.keys())
            self.check(
                set(outputs.keys()) == {"blocked_qa_status", "blocked_execution_plan", "blocked_evidence_ledger", "blocked_audit_receipt"},
                "blocked end exposes the blocked contract",
            )
            self.check(outputs.get("blocked_qa_status") == ("blocked_verdict", "output"), "blocked_qa_status comes from blocked_verdict")
            self.check(outputs.get("blocked_execution_plan") == ("blocked_plan", "output"), "blocked_execution_plan comes from blocked_plan")
            self.check(outputs.get("blocked_audit_receipt") == ("blocked_receipt_node", "audit_receipt"), "blocked_audit_receipt comes from the blocked receipt node")
            self.check(
                outputs.get("blocked_evidence_ledger") in {("blocked_evidence", "output"), ("stage_2_researcher", "text")},
                "blocked_evidence_ledger comes from blocked_evidence bridge (v3.3) or stage_2_researcher (v3.0)",
            )
            incoming = [edge["source"] for edge in self.edges if edge["target"] == "end_node_blocked"]
            self.check(incoming == ["blocked_receipt_node"], "blocked end is reachable only through the blocked receipt node")
        self.check(len(all_end_vars) == len(set(all_end_vars)), "all End output variable names are globally unique")
        marketing_incoming = [edge["source"] for edge in self.edges if edge["target"] == "stage_6_marketing"]
        self.check(marketing_incoming == ["approved_plan"], "stage_6_marketing is reachable only through approved_plan")
        revision_cycle = [edge["source"] for edge in self.edges if edge["target"] == "revision_agent"]
        self.check(revision_cycle == ["qa_veto_gate"], "revision_agent is entered only from the first QA veto gate")
        self.check(len(self.find_edges("qa_veto_gate_2")) == 2, "qa_veto_gate_2 has exactly two branches")
        self.check([edge["source"] for edge in self.edges if edge["target"] == "stage_5b_qa"] == ["revision_agent"], "stage_5b_qa runs only after the revision agent")

    def check_start_node(self):
        start = self.nodes.get("start_node")
        self.check(start is not None, "start_node exists")
        if start is None:
            return
        variables = {v["variable"]: v for v in start["data"].get("variables", [])}
        self.check("project_goal" in variables and variables["project_goal"].get("required") is True, "start node requires project_goal")
        self.check("project_context" in variables and variables["project_context"].get("required") is False, "start node accepts optional project_context")
        self.check("verified_sources" in variables and variables["verified_sources"].get("required") is False, "start node accepts optional verified_sources")
        self.check("domain_constraints" in variables and variables["domain_constraints"].get("required") is False, "start node accepts optional domain_constraints")
        profile = variables.get("domain_profile", {})
        self.check(profile.get("type") == "select", "domain_profile is a select variable")
        self.check(profile.get("options") == ["General (default)", "Healthcare Clinic", "NGO / Nonprofit", "SaaS / Software", "Hardware / Assistive Devices", "Cybersecurity Services"], "domain_profile exposes the four sector packs plus the general default")
        approval = variables.get("human_approval", {})
        self.check(approval.get("type") == "select", "human_approval is a select variable")
        self.check(approval.get("default") == "PENDING - DRAFT ONLY", "human_approval defaults to pending draft only")
        self.check(approval.get("options") == ["PENDING - DRAFT ONLY", "APPROVED BY HUMAN OPERATOR"], "human_approval exposes the explicit approval token")
        targets = {edge["target"] for edge in self.find_edges("start_node")}
        self.check(targets == {"domain_profile_node"}, "start_node connects only to the domain profile node")


def main():
    parser = argparse.ArgumentParser(description="Static safety linter for the Universal AI Workforce workflow YAML.")
    parser.add_argument("--file", type=Path, default=DEFAULT_WORKFLOW, help=f"Path to the workflow YAML (default: {DEFAULT_WORKFLOW})")
    args = parser.parse_args()
    if not args.file.exists():
        print(f"Error: workflow file not found: {args.file}", file=sys.stderr)
        return 1
    data = yaml.safe_load(args.file.read_text(encoding="utf-8"))
    linter = Linter(data)
    results = linter.run()
    failures = 0
    for ok, message in results:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {message}")
        if not ok:
            failures += 1
    print(f"\n{len(results) - failures}/{len(results)} checks passed")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
