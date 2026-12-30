# Demo run summary (mock provider)

| Scenario | Name | End node | Path | Publication status | Blocked by |
|---|---|---|---|---|---|
| scenario_1 | 1 approved path, approval pending, stays draft | end_node_draft | approved | DRAFT - AWAITING HUMAN APPROVAL | - |
| scenario_2 | 2 approved path, human operator authorized | end_node | approved | AUTHORIZED_BY_HUMAN_OPERATOR | - |
| scenario_3 | 3 first QA fails, revision passes re-review | end_node_draft | approved | DRAFT - AWAITING HUMAN APPROVAL | - |
| scenario_4 | 4 first QA fails, re-review fails, blocked | end_node_blocked | blocked | - | qa_veto_gate_2 |
| scenario_5 | 5 malformed QA reply, blocked | end_node_blocked | blocked | - | qa_veto_gate_2 |
| scenario_6 | 6 stage 2 provider failure, upstream gate blocks | end_node_blocked | blocked | - | upstream_error_gate |
| scenario_7 | 7 SaaS domain profile instead of healthcare | end_node_draft | approved | DRAFT - AWAITING HUMAN APPROVAL | - |

Real-model evidence: see runs/ollama_clinic_v2 (Ollama qwen2.5:0.5b, end node END: MARKETING BLOCKED BY QA GATE).