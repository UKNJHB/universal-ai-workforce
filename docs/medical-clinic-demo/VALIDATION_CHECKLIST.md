# Validation Checklist - UNIVERSAL AI WORKFORCE (v2.1)

## 1. Dify DSL & Schema Validation

- [x] Valid YAML syntax (`yaml.safe_load` parses cleanly without errors).
- [x] Top-level keys present: `app`, `kind: app`, `version: 0.1.5`, `workflow`, `dependencies: []`.
- [x] `app.mode` is `workflow` and `app.name` is `UNIVERSAL AI WORKFORCE`.
- [x] `workflow.graph.nodes` contains 23 nodes: 1 start, 9 llm, 4 if-else gates, 3 variable aggregators, 4 code nodes, 2 end nodes.
- [x] `workflow.graph.edges` contains 24 edges with `sourceHandle`, `targetHandle`, `data.sourceType`, and `data.targetType`.
- [x] Start node defines `project_goal` (required), `project_context`, `verified_sources`, `domain_profile`, `domain_constraints`, `human_approval`, and the informational `ai_engine` selector.
- [x] Approved ends (`end_node`, `end_node_draft`) return `final_report`, `qa_status`, `evidence_ledger`, `publication_status`, `audit_receipt`.
- [x] Blocked end returns `blocked_qa_status`, `execution_plan`, `evidence_ledger`, `audit_receipt`.

## 2. Sequential Data Flow & Context Isolation

- [x] Stage 1 reads only `start_node.project_goal`, `start_node.project_context`, `start_node.verified_sources`, and `domain_profile_node.profile_guardrails`.
- [x] Stages 2 to 7, 5R, and 5RQ each read only their declared upstream outputs.
- [x] No full conversation history or duplicated upstream outputs are passed between stages.

## 3. Deterministic Gates (Fail-Closed)

- [x] `upstream_error_gate`: logical OR over Stages 1 to 4 matching `[ERROR - STAGE`; TRUE to `blocked_verdict`, FALSE to `qa_veto_gate`.
- [x] `qa_veto_gate`: logical AND of three conditions on `stage_5_qa.text` (start with exact pass line, not contains the false token, not contains FAIL); TRUE to `approved_verdict`, FALSE to `revision_agent`.
- [x] `qa_veto_gate_2`: same three conditions on `stage_5b_qa.text`; TRUE to `approved_verdict`, FALSE to `blocked_verdict`. No branch back into revision.
- [x] `human_approval_gate`: TRUE only when `start_node.human_approval` contains `APPROVED BY HUMAN OPERATOR`; splits to `end_node` and `end_node_draft`.
- [x] `stage_6_marketing` has exactly one inbound edge, from `approved_verdict`.
- [x] `revision_agent` is entered only from `qa_veto_gate`.
- [x] Both QA default texts start with `QA_VERDICT_JSON: {"qa_pass": false}` and mark marketing `NOT APPROVED`.
- [x] Approved `qa_status` is read from the `approved_verdict` aggregator, never reconstructed by a later model.
- [x] `end_node_blocked` is reachable only through `blocked_receipt_node`.

## 4. Model, Cost & Error Handling

- [x] All 9 LLM nodes use local Ollama (`provider: ollama`, `name: llama3.2:3b`, `mode: chat`) with `switch_model.py` available for bulk switching.
- [x] Zero paid API keys or paid external service dependencies in the workflow itself.
- [x] Every LLM node includes `retry_config` (`retry_enabled: true`, `max_retries: 2`, `retry_interval: 1000`) and `error_strategy: default-value` with explicit provider-neutral fallback text.
- [x] Word-limit constraints embedded in every specialist prompt: 200 / 400 / 300 / 900 / 200 / 900 (revision) / 200 (re-review) / 300 / 1,200.

## 5. Domain Profiles, Evidence & Human Oversight

- [x] `domain_profile_node` implements the Healthcare Clinic, NGO / Nonprofit, SaaS / Software, Hardware / Assistive Devices, and General profiles; missing operator constraints become `NONE_SUPPLIED`.
- [x] No medical or clinic wording remains in any LLM prompt; sector rules arrive through the domain profile and `domain_constraints`.
- [x] Stage 2 emits an Evidence Ledger (`Claim | Source | Status`) and marks missing web search as `[REQUIRES MANUALLY SUPPLIED PUBLIC URLs - Web search unavailable]`.
- [x] A claim may be `SUPPLIED` only when supported by the `verified_sources` pack.
- [x] `publication_status_node` computes `AUTHORIZED_BY_HUMAN_OPERATOR`, `DRAFT - AWAITING HUMAN APPROVAL`, or `NOT APPROVED - QA FAILED`; a human declaration can never authorize a failing verdict.
- [x] `audit_receipt` JSON includes path, blocking gate name, domain profile, approval flag, and marker counts.

## 6. Automated Verification (Run Before Import)

- [x] `python scripts/lint_workflow.py` reports 295/295 checks passed.
- [x] `python scripts/redteam.py` reports ALL CASES PASSED.
- [x] `python scripts/demo_run.py` runs 7 end-to-end scenarios with the expected end node, path, and blocking gate per scenario.

## 7. Post-Import Runtime Checks (For Operator in Dify)

- [ ] Confirm `ollama pull llama3.2:3b` is complete and Ollama is reachable from Dify, or switch models with `switch_model.py`.
- [ ] After importing the workflow YAML into Dify, verify all 9 LLM nodes show the intended model and that the 4 code nodes show python3.
- [ ] Confirm the three if-else gates preserved their operators (`start with`, `not contains`, `contains`).
- [ ] Run a test execution using `docs/medical-clinic-demo/SAMPLE_INPUT.md` and confirm `final_report`, `qa_status`, `publication_status`, and `audit_receipt` return cleanly.
- [ ] Run one negative test with an obviously weak input and confirm the run exits at `MARKETING BLOCKED BY QA GATE`.
- [ ] Keep `Human Approval Declaration` at `PENDING - DRAFT ONLY` until a human operator reviews the draft.
