<div align="center">

<img src="./assets/hero-banner.svg" alt="Universal AI Workforce v3.3 Hero Banner" width="100%" />

<br />

<p>
  <strong>Evidence-driven multi-agent research, planning, and governed execution.</strong><br />
  Built on Dify and Tavily API to turn a single objective into a source-linked, QA-reviewed execution plan — with deterministic gates and human approval at every critical boundary.
</p>

<p>
  <a href="https://udify.app/workflow/CB6tdUgB3DI8Lu1l"><img src="https://img.shields.io/badge/LIVE_DEMO-DIFY_CLOUD-0ea5e9?style=for-the-badge&logo=rocket&logoColor=white" alt="Live Demo" /></a>
  <a href="./workflows/universal_ai_workforce.yml"><img src="https://img.shields.io/badge/WORKFLOW-v3.3_%7C_35_NODES_%7C_37_EDGES-6366f1?style=for-the-badge" alt="Workflow v3.3" /></a>
  <a href="./docs/judge-testing-guide.md"><img src="https://img.shields.io/badge/JUDGE_KIT-11_SCENARIOS-8b5cf6?style=for-the-badge" alt="Judge Kit" /></a>
  <a href="./docs/Universal_AI_Workforce_v3_Technical_Architecture.pdf"><img src="https://img.shields.io/badge/TECH_DOCS-PDF-1e293b?style=for-the-badge" alt="Technical Docs PDF" /></a>
  <img src="https://img.shields.io/badge/PYTHON-3.11%2B-0f172a?style=for-the-badge&logo=python&logoColor=38bdf8" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/STATUS-CHAMPIONSHIP_PROTOTYPE-334155?style=for-the-badge" alt="Status" />
</p>

<p>
  <a href="#how-it-works">How It Works</a> &nbsp;&bull;&nbsp;
  <a href="#workflow-architecture">Architecture</a> &nbsp;&bull;&nbsp;
  <a href="#validation--testing-results">Validation</a> &nbsp;&bull;&nbsp;
  <a href="#demo--documentation">Demo &amp; Docs</a> &nbsp;&bull;&nbsp;
  <a href="#team--contributors">Team</a>
</p>

</div>

---

## The Problem

Turning an early-stage objective into an execution-ready plan requires research, strategy, operational planning, and independent review. When done in a single unstructured AI chat:

| Failure Mode | Impact |
| :--- | :--- |
| **Fragmented Research** | Evidence is scattered, unindexed, or missing clickable source links. |
| **Mixed Facts & Assumptions** | Generated projections read like verified claims. |
| **Self-Review Bias** | The same model that drafts the plan is often the only one checking it. |
| **No Hard Failure Boundaries** | Errors or unsupported outputs flow silently into launch copy. |
| **Unclear Release Authority** | Drafts lack a structured distinction between pending review and approved output. |

---

## Our Solution

**Universal AI Workforce** replaces ad-hoc prompting with a **governed, sequential Dify workflow**:

- **Grounded External Research:** Three independent Tavily searches (`Market`, `Competitors`, `Pricing`) populate a normalized **Sources Registry** with stable IDs (`S01`, `S02`, ...).
- **Traceable Evidence Ledger:** Claims are separated into `SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, `CONFLICTING`, `STALE`, and `SUPPLIED` using explicit extraction markers.
- **Independent Adversarial QA:** A dedicated QA role evaluates the execution plan and emits a strict machine-checked verdict (`QA_VERDICT_JSON: {"qa_pass": true|false}`).
- **Fail-Closed Deterministic Gates:** Upstream errors, unusable research, failed QA verdicts, or invalid final reports block progression automatically.
- **Human-in-the-Loop Authority:** Even passing plans remain `DRAFT - AWAITING HUMAN APPROVAL` until explicitly authorized by an operator.

> *Decision support, not an autonomous operator:* this system structures research, planning, and auditability—it does **not** guarantee factual truth (`semantic_claims_verified: false`) or execute business operations.

---

## How It Works

<div align="center">
  <img src="./assets/pipeline-animation.svg" alt="Universal AI Workforce v3.3 Animated Pipeline" width="100%" />
</div>

1. **Scope & Guardrails:** User submits an objective, context, optional verified sources, search keywords, and a Domain Profile (`General`, `Healthcare Clinic`, `NGO / Nonprofit`, `SaaS / Software`, `Hardware / Assistive Devices`, or `Cybersecurity Services`).
2. **Automated Web Research:** A deterministic query builder creates three privacy-safe queries sent to Tavily (`Market`, `Competitors`, `Pricing`). Results are deduplicated, normalized, and checked by the **Research Quality Gate** (`COMPLETE`, `PARTIAL`, `SUPPLIED_ONLY`, or `FAILED`).
3. **Structured Strategy & Pilot Plan:** Research feeds strategy and a concrete four-week pilot execution plan with privacy-safe aggregate KPIs.
4. **Independent QA & Bounded Revision:** Stage 5 audits the plan. A **QA Veto Gate** enforces the structured JSON verdict. If it fails, one bounded revision (`5R`) and re-review (`5RQ`) run; a second failure routes to `MARKETING BLOCKED BY QA GATE`.
5. **Synthesis, Validation & Human Decision:** Growth copy and the 12-section executive report run **only after QA passes**. A deterministic **Report Validation Gate** checks required sections, Source IDs, URLs, error markers, and new numbers before the **Human Approval Gate** separates `DRAFT` from `APPROVED`.

---

## The 7 Specialized AI Agents

| Stage | Core AI Role | Responsibility |
| :---: | :--- | :--- |
| **1** | **Ops Planner** | Defines project scope, requirements, constraints, deliverables, and carried-forward verified facts. |
| **2** | **Market & Solutions Researcher** | Analyzes market demand, competitors, and pricing from the Sources Registry; builds the Evidence Ledger. |
| **3** | **Business & Strategy Planner** | Produces a practical, cost-conscious strategy while preserving verification markers. |
| **4** | **Execution Builder** | Turns strategy into a four-week pilot roadmap, content calendar, improvements, and KPIs. |
| **5** | **QA & Reviewer** | Performs independent adversarial audit with a strict `QA_VERDICT_JSON` verdict contract. |
| **6** | **Growth & Marketing Specialist** | Drafts customer acquisition copy (**executed only after QA passes**). |
| **7** | **Executive Synthesizer** | Compiles the structured 12-section report with linked sources and approval checklist. |

> **Conditional Roles (Not Core Agents):** `5R. Revision Agent` and `5RQ. QA Re-Reviewer` execute **only** when the first QA Veto Gate fails, bounded to **one revision round** with no loop back.

---

## Workflow Architecture

**Current Source of Truth:** [`workflows/universal_ai_workforce.yml`](./workflows/universal_ai_workforce.yml) — **`v3.3` | 35 Nodes | 37 Edges | 20 Globally Unique End Outputs**

| Node Type | Count | Components |
| :--- | :---: | :--- |
| **Start** | `1` | `start_node` (8 input variables) |
| **LLM** | `9` | 7 core AI roles + 2 conditional (`revision_agent`, `stage_5b_qa`) |
| **HTTP Request** | `3` | `tavily_market_search`, `tavily_competitor_search`, `tavily_pricing_search` |
| **Code** | `5` | `domain_profile_node`, `search_query_builder`, `sources_registry_node`, `publication_status_node`, `blocked_receipt_node` |
| **If/Else Gates** | `6` | `research_quality_gate`, `upstream_error_gate`, `qa_veto_gate`, `qa_veto_gate_2`, `report_validation_gate`, `human_approval_gate` |
| **Variable Aggregators** | `7` | `approved_verdict`, `approved_plan`, `blocked_verdict`, `blocked_plan`, `blocked_evidence`, `blocked_strategy`, `blocked_execution` |
| **End** | `4` | `end_node` (`approved_*`), `end_node_draft` (`draft_*`), `end_node_blocked` (`blocked_*`), `end_node_report_blocked` (`invalid_*`) |
| **Total** | **`35`** | **`37` edges** |

*Historical reference retained:* [`workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml) (`v3.0`, 32 nodes / 34 edges) and [`workflows/UNIVERSAL AI WORKFORCE v3.0.ifpkg`](./workflows/UNIVERSAL%20AI%20WORKFORCE%20v3.0.ifpkg).

<details>
<summary><strong>View Dify Cloud Canvas Screenshots</strong></summary>

<br />

| Full 35-Node Workflow Overview | Tavily Research Chain & Quality Gate |
| :---: | :---: |
| ![Full Workflow](./docs/visuals/workflow_overview.jpg) | ![Research Pipeline](./docs/visuals/workflow_research.jpg) |

| Independent QA, Veto & Bounded Revision | Report Validation & Human Approval Ends |
| :---: | :---: |
| ![QA Gates](./docs/visuals/workflow_qa_gates.jpg) | ![Outputs](./docs/visuals/workflow_outputs.jpg) |

</details>

---

## Quality Assurance & Human Oversight

These mechanisms are **deterministic workflow controls**, not independent AI agents:

- **Research Quality Gate:** Blocks runs with `FAILED` research before Stage 2; permits `COMPLETE`, `PARTIAL`, and `SUPPLIED_ONLY` with explicit warnings.
- **Upstream Error Gate:** Detects `[ERROR - STAGE` defaults from Stages 1–4 and routes straight to the blocked path.
- **Hard QA Veto Gates (`qa_veto_gate`, `qa_veto_gate_2`):** Require exact prefix `QA_VERDICT_JSON: {"qa_pass": true}` and reject `"qa_pass": false` or `FAIL`.
- **Report Validation Gate:** Verifies 12 required headings, Evidence Ledger markers, Source ID existence, URL validity, error markers, and newly introduced numeric claims.
- **Human Approval Gate:** Splits valid outputs into `DRAFT - AWAITING HUMAN APPROVAL` (default) or `AUTHORIZED_BY_HUMAN_OPERATOR`.
- **Audit Receipts:** Structured JSON emitted on every terminal path recording `path`, `research_status`, `qa_pass`, `blocked_by`, `source_count`, `semantic_claims_verified: false`, and `needs_verification_markers`.

---

## Technology Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| **Orchestration** | [Dify](https://dify.ai/) (DSL v0.1.5) | Visual multi-agent workflow engine & cloud hosting |
| **Web Research** | [Tavily Search API](https://tavily.com/) | Market, competitor, and pricing retrieval (`POST /search`) |
| **LLM Providers** | Gemini / Groq / OpenAI-compatible | Configured per environment (no keys committed in repo) |
| **Local Tooling** | Python 3.11+ & `PyYAML` (MIT) | Linter, red-team suite, demo & judge runners ([`requirements.txt`](./requirements.txt)) |
| **CI Automation** | GitHub Actions | Automated syntax, lint, red-team, demo & judge checks ([`.github/workflows/ci.yml`](./.github/workflows/ci.yml)) |

---

## Validation & Testing Results

### Automated Local Verification Suite (`chore/repository-security-and-consistency`)

| Check | Command | Result |
| :--- | :--- | :--- |
| **Python Syntax** | `python -m py_compile scripts/*.py` | **PASSED** (6/6 files, exit `0`) |
| **Workflow Linter (v3.3)** | `python scripts/lint_workflow.py` | **333 / 333 checks passed** (exit `0`) |
| **Workflow Linter (v3.0 legacy)** | `python scripts/lint_workflow.py --file workflows/universal_ai_workforce_medical_clinic.yml` | **327 / 327 checks passed** (exit `0`) |
| **Red-Team Governance (v3.3 & v3.0)** | `python scripts/redteam.py` | **ALL CASES PASSED** (exit `0`) |
| **Demo Scenarios (Mock)** | `python scripts/demo_run.py` | **7 / 7 scenarios passed** (exit `0`) |
| **Judge Testing Kit (Mock)** | `python scripts/judge_demo.py` | **11 / 11 scenarios passed** (`SIMULATED / MOCK`, exit `0`) |

### Documented Live Dify Cloud Run (`v3.0.0` — Moroccan SME Cybersecurity)

| Metric | Recorded Value |
| :--- | :--- |
| **End Path** | `DRAFT - AWAITING HUMAN APPROVAL` |
| **Research Status** | `PARTIAL` (`5` sources: `S01`–`S05`) |
| **QA Verdict** | `qa_pass: true` |
| **Verification Markers** | `11` `[NEEDS VERIFICATION]` flags |
| **Semantic Claims Verified** | `false` (deterministic checks only) |

![Live Dify Cloud Run](./docs/visuals/live_run_01.jpg)

> Full execution log and source list: [`docs/live-dify-run-cybersecurity-morocco.md`](./docs/live-dify-run-cybersecurity-morocco.md)

---

## Project Structure

```text
universal-ai-workforce/
├── assets/
│   ├── hero-banner.svg                     # Animated hero visual
│   └── pipeline-animation.svg              # Animated multi-agent pipeline diagram
├── workflows/
│   ├── universal_ai_workforce.yml          # Current v3.3 workflow (35 nodes, 37 edges)
│   ├── universal_ai_workforce_medical_clinic.yml  # Legacy v3.0 reference (32 nodes, 34 edges)
│   └── UNIVERSAL AI WORKFORCE v3.0.ifpkg   # Packaged v3.0 Dify export
├── scripts/
│   ├── lint_workflow.py                    # Version-aware graph & contract linter
│   ├── redteam.py                          # Adversarial & fail-closed governance tests
│   ├── demo_run.py                         # 7 end-to-end mock scenarios
│   ├── judge_demo.py                       # 11 reproducible judge scenarios
│   ├── run_workflow.py                     # Local workflow runner (mock/Ollama/OpenAI)
│   └── switch_model.py                     # Bulk LLM provider/model switcher
├── examples/
│   ├── judge_cybersecurity_morocco.json    # Primary competition demo input
│   ├── clinic_input.json                   # Historical healthcare example
│   └── saas_input.json                     # SaaS example
├── docs/
│   ├── Universal_AI_Workforce_v3_Technical_Architecture.pdf
│   ├── Universal_AI_Workforce_v3_Project_Overview.pdf
│   ├── Universal_AI_Workforce_Championship_Presentation.pdf
│   ├── judge-testing-guide.md
│   ├── judge-scenarios.md
│   ├── live-dify-run-cybersecurity-morocco.md
│   ├── medical-clinic-demo/                # Historical v2.1 demo docs
│   └── visuals/                            # Dify canvas & live run screenshots
├── .github/workflows/ci.yml                # GitHub Actions verification pipeline
├── .env.example                            # Safe placeholder environment template
├── requirements.txt                        # Direct Python dependencies (PyYAML)
└── CHANGELOG.md                            # Release history (v2.0.0 → v3.3.0)
```

---

## Demo & Documentation

- **Live Dify Cloud Demo:** [**https://udify.app/workflow/CB6tdUgB3DI8Lu1l**](https://udify.app/workflow/CB6tdUgB3DI8Lu1l)  
  *Evaluation notice: public demo runs consume external API/model quotas and are subject to availability and usage limits. No end-user auth or rate limiting is currently enforced.*
- **Quick Local Setup:**
  ```bash
  pip install -r requirements.txt
  python scripts/lint_workflow.py
  python scripts/redteam.py
  python scripts/demo_run.py
  python scripts/judge_demo.py
  ```
- **Guides & PDFs:** [Judge Testing Guide](./docs/judge-testing-guide.md) &bull; [11 Judge Scenarios](./docs/judge-scenarios.md) &bull; [Technical Architecture PDF](./docs/Universal_AI_Workforce_v3_Technical_Architecture.pdf) &bull; [Project Overview PDF](./docs/Universal_AI_Workforce_v3_Project_Overview.pdf) &bull; [Championship Presentation PDF](./docs/Universal_AI_Workforce_Championship_Presentation.pdf) &bull; [Changelog](./CHANGELOG.md)

---

## Future Roadmap

*(Planned directions — **not** currently implemented)*

- **Authenticated Approver Identity:** Replace self-declared approval dropdown with OAuth/RBAC signed approvals.
- **Claim-Level Semantic Verification:** Upgrade deterministic citation checks with automated claim-to-source entailment verification.
- **Post-QA Review Pass:** Extend QA auditing to cover Stage 6 (Growth) and Stage 7 (Executive Report) outputs.
- **Multi-Tenant SaaS Layer:** Isolated customer workspaces, encrypted per-tenant API vaults, usage metering, and rate limits.
- **Formal Data Governance:** Written retention, storage, and deletion policy aligned with privacy regulations.

---

## Team & Contributors

Presented at the **Create AI Agents Championship**

| Contributor | Specialization |
| :--- | :--- |
| **Badre Ben Rabbar** | Digital Infrastructure &bull; Systems &amp; Networks |
| **Anas Ramin** | Data Science &bull; Python &bull; SQL &bull; Power BI |

---

<div align="center">
  <sub><strong>All Rights Reserved &mdash; No Open-Source License Granted.</strong> Published publicly as a technical showcase and competition submission. No permission is granted to copy, modify, redistribute, or use this code or workflow commercially without written authorization from the authors.</sub>
</div>
