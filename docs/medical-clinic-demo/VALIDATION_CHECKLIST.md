# Validation Checklist — UNIVERSAL AI WORKFORCE (MEDICAL CLINIC EDITION)

## 1. Dify DSL & Schema Validation (Verified)

- [x] Valid YAML syntax (`yaml.safe_load` parses cleanly without errors).
- [x] Top-level keys present: `app`, `kind: app`, `version: 0.1.5`, `workflow`, `dependencies: []`.
- [x] `app.mode` is `workflow` and `app.name` is `UNIVERSAL AI WORKFORCE — MEDICAL CLINIC EDITION`.
- [x] `workflow.graph.nodes` contains 9 nodes (`start_node`, 7 sequential `llm` nodes, `end_node`), each wrapped with `type: custom` and valid `position` / `positionAbsolute` coordinates.
- [x] `workflow.graph.edges` contains 8 sequential edges with `sourceHandle: source`, `targetHandle: target`, `data.sourceType`, and `data.targetType`.
- [x] Start node defines `project_goal` (`required: true`, `type: paragraph`) and `clinic_context` (`required: false`, `type: paragraph`).
- [x] End node returns `final_report` (`['stage_7_reporter', 'text']`) and `qa_status` (`['stage_5_qa', 'text']`).

## 2. Sequential Data Flow & Context Isolation (Verified)

- [x] Stage 1 (`stage_1_ops_planner`) references **only** `start_node.project_goal` and `start_node.clinic_context`.
- [x] Stages 2–7 each reference **only** the immediately preceding stage's `.text` output (`{{#prev_node_id.text#}}`).
- [x] No full conversation history or duplicated upstream outputs are passed between stages.

## 3. Model, Cost & Error Handling (Verified)

- [x] All 7 LLM nodes use local **Ollama** (`provider: ollama`, `name: llama3.2:3b`, `mode: chat`).
- [x] Zero paid API keys or paid external service dependencies.
- [x] Every LLM node includes `retry_config` (`retry_enabled: true`, `max_retries: 2`, `retry_interval: 1000`) and `error_strategy: default-value` with explicit fallback text.
- [x] Word-limit constraints embedded in every specialist prompt:
  - Stage 1: 200 words | Stage 2: 400 words | Stage 3: 300 words | Stage 4: 900 words | Stage 5: 200 words | Stage 6: 300 words | Stage 7: 1,200 words.

## 4. Medical Safety & Ethical Guardrails (Verified)

- [x] Prompts explicitly forbid inventing clinic services, prices, opening hours, qualifications, or medical claims.
- [x] Prompts explicitly forbid using patient records, private medical data, diagnoses, or personalized treatment advice.
- [x] Unverified information is required to be tagged `[NEEDS VERIFICATION]`.
- [x] Stage 2 explicitly marks missing web search as `[REQUIRES MANUALLY SUPPLIED PUBLIC URLs — Web search unavailable]` and forbids fabricating search results.
- [x] Stage 6 & Stage 7 enforce `NOT APPROVED` when `QA_STATUS: FAIL`, and `DRAFT — AWAITING HUMAN APPROVAL` otherwise.

## 5. Post-Import Runtime Checks (For Operator in Dify)

- [ ] Confirm `ollama pull llama3.2:3b` is complete and Ollama is reachable from Dify (`http://host.docker.internal:11434` or `http://localhost:11434`).
- [ ] After importing `universal_ai_workforce_medical_clinic.yml` into Dify, verify all 7 LLM nodes show `llama3.2:3b` selected (if on Dify v1.x plugin architecture, re-select the Ollama plugin model in each node if prompted).
- [ ] Run a test execution using `SAMPLE_INPUT.md` and confirm `final_report` and `qa_status` return cleanly.
