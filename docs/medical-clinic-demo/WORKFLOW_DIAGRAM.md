# Seven-Stage Workflow Diagram

## Architecture Overview

Each stage connects **only** to the immediately following stage. No complete conversation history or duplicated upstream outputs are passed between nodes.

```mermaid
flowchart LR
    S["Start Node\n(project_goal, clinic_context?)"] --> S1["1. Ops Planner\n(Max 200 words)\nScope, Reqs, Constraints"]
    S1 --> S2["2. Market & Solutions Researcher\n(Max 400 words)\nPublic URLs / Local Tools"]
    S2 --> S3["3. Business & Strategy Planner\n(Max 300 words)\nLow-Cost Strategy"]
    S3 --> S4["4. Execution Builder\n(Max 900 words)\nRoadmap, 30-Day Cal, KPIs"]
    S4 --> S5["5. QA & Reviewer\n(Max 200 words)\nPASS / FAIL + Ethics Audit"]
    S5 --> S6["6. Growth & Marketing Specialist\n(Max 300 words)\n3 Draft Posts + Distribution"]
    S6 --> S7["7. Memory & Reporter\n(Max 1,200 words)\nFinal Presentation Report"]
    S7 --> E["End Node\nOutputs: final_report, qa_status"]
```

## Stage-by-Stage Data Contract

| Stage | Node ID | Input Variable(s) | Output Limit | Error Handling |
| :--- | :--- | :--- | :--- | :--- |
| **Start** | `start_node` | `project_goal` (req), `clinic_context` (opt) | — | Form validation |
| **1. Ops Planner** | `stage_1_ops_planner` | `start_node.project_goal`, `start_node.clinic_context` | 200 words | 2 retries + `default-value` |
| **2. Market & Solutions Researcher** | `stage_2_researcher` | `stage_1_ops_planner.text` | 400 words | 2 retries + `default-value` |
| **3. Business & Strategy Planner** | `stage_3_strategy` | `stage_2_researcher.text` | 300 words | 2 retries + `default-value` |
| **4. Execution Builder** | `stage_4_execution` | `stage_3_strategy.text` | 900 words | 2 retries + `default-value` |
| **5. QA & Reviewer** | `stage_5_qa` | `stage_4_execution.text` | 200 words | 2 retries + `default-value` (`QA_STATUS: FAIL`) |
| **6. Growth & Marketing Specialist** | `stage_6_marketing` | `stage_5_qa.text` | 300 words | 2 retries + `default-value` (`NOT APPROVED`) |
| **7. Memory & Reporter** | `stage_7_reporter` | `stage_6_marketing.text` | 1,200 words | 2 retries + `default-value` |
| **End** | `end_node` | `stage_7_reporter.text`, `stage_5_qa.text` | — | Returns `final_report` & `qa_status` |
