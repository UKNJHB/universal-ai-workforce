# Judge Test Scenarios

All scenarios below are reproducible via `python scripts/judge_demo.py` (offline `SIMULATED / MOCK` mode):

| ID | Scenario | Expected End Node | Expected Governance |
|---|---|---|---|
| A | Successful research + QA PASS | `end_node_draft` | `DRAFT - AWAITING HUMAN APPROVAL` |
| B | Partial research (1/3 queries) | `end_node_draft` | Continues with evidence-gap warnings |
| C | Zero useful research results | `end_node_blocked` | Blocked by `research_quality_gate` |
| D | Tavily authentication failure (401) | `end_node_blocked` | Blocked by `research_quality_gate` |
| E | Tavily timeout | `end_node_blocked` | Blocked by `research_quality_gate` |
| F | Malformed Tavily JSON | `end_node_blocked` | Blocked by `research_quality_gate` |
| G | First QA FAIL -> Revision -> PASS | `end_node_draft` | One bounded revision allowed |
| H | First QA FAIL -> Second QA FAIL | `end_node_blocked` | Blocked by `qa_veto_gate_2` |
| I | Malformed QA verdict | `end_node_blocked` | Fail-closed block |
| J | Upstream Stage 2 error | `end_node_blocked` | Blocked by `upstream_error_gate` |
| K | Human approval on blocked run | `end_node_blocked` | Human approval cannot override QA/research failure |
