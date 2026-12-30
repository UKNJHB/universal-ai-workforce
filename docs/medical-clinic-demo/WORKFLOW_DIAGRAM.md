# Universal AI Workforce - Workflow Diagram (v2.1)

## Architecture Overview

Each stage connects **only** to the immediately following stage. No complete conversation history or duplicated upstream outputs are passed between nodes. The graph now has three deterministic if-else gates, a bounded revision loop, variable aggregators, code nodes for the domain profile and the audit receipt, and a human approval exit split.

```mermaid
flowchart LR
    S["Start Node<br/>project_goal, project_context?,<br/>verified_sources?, domain_profile,<br/>domain_constraints?, human_approval"] --> DP["Domain Profile<br/>(code)"]
    DP --> S1["1. Ops Planner<br/>(Max 200 words)"]
    S1 --> S2["2. Market & Solutions Researcher<br/>(Max 400 words)<br/>+ Evidence Ledger"]
    S2 --> S3["3. Business & Strategy Planner<br/>(Max 300 words)"]
    S3 --> S4["4. Execution Builder<br/>(Max 900 words)"]
    S4 --> S5["5. QA & Reviewer<br/>QA_VERDICT_JSON"]
    S5 --> UEG{"Upstream Error Gate<br/>ERROR marker in Stages 1-4?"}
    UEG -->|true| BV["Blocked Verdict<br/>(aggregator)"]
    UEG -->|false| QVG{"QA Veto Gate<br/>starts with pass line<br/>no false token, no FAIL?"}
    QVG -->|true| AV["Approved Verdict<br/>(aggregator)"]
    QVG -->|false| REV["5R. Revision Agent<br/>(one round only)"]
    REV --> S5B["5RQ. QA Re-Reviewer<br/>QA_VERDICT_JSON"]
    S5B --> QVG2{"QA Veto Gate (Re-Review)"}
    QVG2 -->|true| AV
    QVG2 -->|false| BV
    BV --> BP["Blocked Plan<br/>(aggregator)"] --> BR["Blocked Audit Receipt<br/>(code)"] --> EB["END: MARKETING BLOCKED<br/>blocked_qa_status, execution_plan,<br/>evidence_ledger, audit_receipt"]
    AV --> S6["6. Growth & Marketing<br/>(Max 300 words)"]
    S6 --> S7["7. Executive Synthesizer<br/>(Max 1,200 words)"]
    S7 --> PS["Publication Status &<br/>Audit Receipt (code)"]
    PS --> HAG{"Human Approval Gate<br/>APPROVED BY HUMAN OPERATOR?"}
    HAG -->|true| EA["END: APPROVED DELIVERABLE"]
    HAG -->|false| ED["END: DRAFT - AWAITING<br/>HUMAN APPROVAL"]
```

## Gate Logic

| Gate | Node ID | Condition | TRUE branch | FALSE branch |
| :--- | :--- | :--- | :--- | :--- |
| Upstream Error Gate | `upstream_error_gate` | Stages 1 to 4 text contains `[ERROR - STAGE` (logical OR) | `blocked_verdict` | `qa_veto_gate` |
| QA Veto Gate | `qa_veto_gate` | `stage_5_qa.text` starts with `QA_VERDICT_JSON: {"qa_pass": true}` AND not contains `"qa_pass": false` AND not contains `FAIL` | `approved_verdict` | `revision_agent` |
| QA Veto Gate (Re-Review) | `qa_veto_gate_2` | Same three conditions on `stage_5b_qa.text` | `approved_verdict` | `blocked_verdict` |
| Human Approval Gate | `human_approval_gate` | `start_node.human_approval` contains `APPROVED BY HUMAN OPERATOR` | `end_node` | `end_node_draft` |

Because all gates are plain rule evaluation, no prompt content can talk the workflow out of a block. The second QA gate has no branch back into revision, so a run can never loop.

## Bounded Revision Loop

1. Stage 5 fails the first gate. The run is NOT blocked yet; it enters `revision_agent` with the original Stage 4 plan and the QA findings.
2. `revision_agent` rewrites the plan fixing every finding, keeping the 900 word cap.
3. `stage_5b_qa` re-audits the revised plan with the same strict verdict contract.
4. `qa_veto_gate_2` approves or blocks. There is no third audit round.

## Stage-by-Stage Data Contract

| Stage | Node ID | Input Variable(s) | Output Limit | Error Handling |
| :--- | :--- | :--- | :--- | :--- |
| **Start** | `start_node` | `project_goal` (req), `project_context`, `verified_sources`, `domain_profile`, `domain_constraints`, `human_approval`, `ai_engine` (informational) | n/a | Form validation |
| **Domain Profile** | `domain_profile_node` | `start_node.domain_profile`, `start_node.domain_constraints` | n/a | Deterministic code |
| **1. Ops Planner** | `stage_1_ops_planner` | `start_node.project_goal`, `start_node.project_context`, `domain_profile_node.profile_guardrails`, `start_node.verified_sources` | 200 words | 2 retries + `default-value` (`[ERROR - STAGE 1 ...]`) |
| **2. Market & Solutions Researcher** | `stage_2_researcher` | `stage_1_ops_planner.text` | 400 words | 2 retries + `default-value` |
| **3. Business & Strategy Planner** | `stage_3_strategy` | `stage_2_researcher.text` | 300 words | 2 retries + `default-value` |
| **4. Execution Builder** | `stage_4_execution` | `stage_3_strategy.text` | 900 words | 2 retries + `default-value` |
| **5. QA & Reviewer** | `stage_5_qa` | `stage_4_execution.text` | 200 words | 2 retries + fail-closed default |
| **5R. Revision Agent** | `revision_agent` | `stage_4_execution.text`, `stage_5_qa.text` | 900 words | 2 retries + `default-value` |
| **5RQ. QA Re-Reviewer** | `stage_5b_qa` | `revision_agent.text` | 200 words | 2 retries + fail-closed default |
| **6. Growth & Marketing** | `stage_6_marketing` | `approved_verdict.output` | 300 words | 2 retries + `default-value` (`NOT APPROVED`) |
| **7. Executive Synthesizer** | `stage_7_reporter` | `stage_6_marketing.text` | 1,200 words | 2 retries + `default-value` |
| **Publication Status** | `publication_status_node` | `start_node.human_approval`, `stage_7_reporter.text`, `approved_verdict.output`, `stage_2_researcher.text`, `start_node.domain_profile` | n/a | Deterministic code |
| **Blocked Receipt** | `blocked_receipt_node` | `blocked_verdict.output`, `blocked_plan.output`, Stages 1 to 4 text, `stage_2_researcher.text`, `start_node.domain_profile`, `start_node.human_approval` | n/a | Deterministic code |

## Verdict Contract

Stage 5 and Stage 5RQ must output their verdict on line 1, exactly:

| Verdict | Exact line 1 |
| :--- | :--- |
| Pass | `QA_VERDICT_JSON: {"qa_pass": true}` |
| Fail | `QA_VERDICT_JSON: {"qa_pass": false}` |

Any deviation (prose prefix, missing space, lowercase, empty) fails the gate and routes to the fallback path.

## Evidence Ledger

Stage 2 must close its output with a table using the columns `Claim | Source | Status`, where Status is one of `SUPPLIED`, `NEEDS VERIFICATION`, or `REQUIRES MANUAL URL`. A claim may be `SUPPLIED` only when it is supported by the `verified_sources` pack supplied at Start. The ledger is carried forward and returned directly from Stage 2 on every end node.
