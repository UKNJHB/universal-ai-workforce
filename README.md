<div align="center">

# Universal AI Workforce v3.3

**Evidence-Driven Multi-Agent Research, Planning & Governed Execution**  
*From a single objective to a structured, source-linked, QA-reviewed action plan — with human authority at the end.*

[![Live Dify Demo](https://img.shields.io/badge/Live%20Demo-Dify%20Cloud-2563eb?style=for-the-badge)](https://udify.app/workflow/CB6tdUgB3DI8Lu1l)
[![Architecture](https://img.shields.io/badge/Dify%20DSL-35%20Nodes%20%7C%2037%20Edges-7c3aed?style=for-the-badge)](./workflows/universal_ai_workforce.yml)
[![Judge Kit](https://img.shields.io/badge/Judge%20Kit-11%20Scenarios-059669?style=for-the-badge)](./docs/judge-testing-guide.md)
[![Technical Docs](https://img.shields.io/badge/Technical%20Docs-PDF-dc2626?style=for-the-badge)](./docs/Universal_AI_Workforce_v3_Technical_Architecture.pdf)
[![Presentation](https://img.shields.io/badge/Championship-Presentation%20PDF-9333ea?style=for-the-badge)](./docs/Universal_AI_Workforce_Championship_Presentation.pdf)

**Presented at the Create AI Agents Championship**

</div>

---

## 1. Project Vision

Most AI tools generate plausible text in a single unstructured chat where facts, assumptions, and unchecked recommendations blur together. **Universal AI Workforce** turns a single project objective into a **source-linked, risk-aware execution plan** and shows exactly why that plan is **approved, revised, or blocked**.

```text
EVIDENCE (Tavily) → ANALYSIS (7 AI Roles) → INDEPENDENT QA (Veto Gate) → GOVERNED DECISION (Human Approval)
```

This system provides structured decision support and auditability. It does **not** guarantee business success, establish absolute factual truth, or autonomously execute business operations.

---

## 2. Key Capabilities

- **Live Web Research (Tavily):** Runs three independent searches (`Market`, `Competitors`, `Pricing`) via `POST https://api.tavily.com/search` using a Dify secret environment variable (`TAVILY_API_KEY`).
- **Normalized Sources Registry:** Deduplicates URLs, assigns stable IDs (`S01`, `S02`, ...), and records category, domain, snippet, publication date (when provided), retrieval timestamp, and Tavily relevance score.
- **Evidence Ledger & Status Classification:** Distinguishes `SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, `CONFLICTING`, `STALE`, and `SUPPLIED` claims with explicit `EVIDENCE_LEDGER_START` / `EVIDENCE_LEDGER_END` extraction markers.
- **Research Quality Gate & Fallback:** Routes `FAILED` runs (zero usable sources) to the blocked path; supports `PARTIAL` and `SUPPLIED_ONLY` with explicit warnings when live searches are incomplete or unavailable.
- **Domain Profiles:** Deterministic sector guardrails (`General (default)`, `Healthcare Clinic`, `NGO / Nonprofit`, `SaaS / Software`, `Hardware / Assistive Devices`, `Cybersecurity Services`).
- **Fail-Closed Deterministic Governance:** Upstream Error Gate, structured `QA_VERDICT_JSON` contract, hard QA Veto Gates, Report Validation Gate, Human Approval Gate, and JSON Audit Receipts.

---

## 3. Architecture Overview (v3.3 — 35 Nodes, 37 Edges)

Source of truth: [`workflows/universal_ai_workforce.yml`](./workflows/universal_ai_workforce.yml)

| Node Type | Count | Nodes |
|---|---:|---|
| Start | 1 | `start_node` (`project_goal`, `project_context`, `verified_sources`, `domain_profile`, `domain_constraints`, `human_approval`, `ai_engine`, `search_keywords`) |
| Code | 5 | `domain_profile_node`, `search_query_builder`, `sources_registry_node`, `publication_status_node`, `blocked_receipt_node` |
| HTTP Request | 3 | `tavily_market_search`, `tavily_competitor_search`, `tavily_pricing_search` |
| LLM | 9 | 7 core AI roles + 1 conditional `revision_agent` + 1 conditional `stage_5b_qa` re-reviewer |
| If/Else | 6 | `research_quality_gate`, `upstream_error_gate`, `qa_veto_gate`, `qa_veto_gate_2`, `report_validation_gate`, `human_approval_gate` |
| Variable Aggregator | 7 | `approved_verdict`, `approved_plan`, `blocked_verdict`, `blocked_plan`, `blocked_evidence`, `blocked_strategy`, `blocked_execution` |
| End | 4 | `end_node` (Approved), `end_node_draft` (Draft), `end_node_blocked` (QA/Research Blocked), `end_node_report_blocked` (Report Validation Blocked) |
| **Total** | **35** | **37 edges** (20 globally unique End output variables: `approved_*`, `draft_*`, `blocked_*`, `invalid_*`) |

> **Historical versions retained for reference:** [`workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml) (`v3.0`, 32 nodes / 34 edges) and [`workflows/UNIVERSAL AI WORKFORCE v3.0.ifpkg`](./workflows/UNIVERSAL%20AI%20WORKFORCE%20v3.0.ifpkg). See [`CHANGELOG.md`](./CHANGELOG.md) for version history (`v2.0.0` → `v3.3.0`).

---

## 4. Seven Core AI Roles & Conditional Revision

| Stage | Role | Responsibility |
|---:|---|---|
| 1 | **Ops Planner** | Defines scope, requirements, constraints, deliverables, and carried-forward verified facts. |
| 2 | **Market & Solutions Researcher** | Analyzes market, customer needs, competitors, and pricing from the Sources Registry and builds the Evidence Ledger. |
| 3 | **Business & Strategy Planner** | Translates findings into a practical, cost-conscious strategy while preserving verification markers. |
| 4 | **Execution Builder** | Turns strategy into a four-week pilot roadmap, content calendar, improvements, and privacy-safe KPIs. |
| 5 | **QA & Reviewer (Independent)** | Performs adversarial audit and emits `QA_VERDICT_JSON: {"qa_pass": true|false}` on line 1. |
| 6 | **Growth & Marketing Specialist** | Drafts customer acquisition copy (**runs only after QA passes**). |
| 7 | **Executive Synthesizer** | Compiles the 12-section evidence-backed executive report for deterministic validation. |

**Conditional Revision Mechanism (exactly 1 round, never loops):**  
If Stage 5 fails the first QA Veto Gate, **5R. Revision Agent** rewrites the plan to address QA findings and **5RQ. QA Re-Reviewer** audits it once more. If the second verdict fails or is malformed, `qa_veto_gate_2` routes directly to `end_node_blocked`.

*Note: Code nodes, deterministic If/Else gates, the Evidence Ledger, Variable Aggregators, and the Human Approval Gate are **not** AI agents.*

---

## 5. Technical Stack & Third-Party Components

| Layer | Component | Notes |
|---|---|---|
| **Orchestration** | [Dify](https://dify.ai/) (Workflow DSL v0.1.5) | External platform (not redistributed under our terms) |
| **Web Research** | [Tavily Search API](https://tavily.com/) | External API (`POST https://api.tavily.com/search`), key stored as secret env var |
| **LLM Providers** | Gemini / Groq / OpenAI-compatible | Configured per environment in Dify Studio or local runner |
| **Local Tooling** | Python 3.11+ & `PyYAML` (MIT) | Listed in [`requirements.txt`](./requirements.txt) |
| **CI** | GitHub Actions | Runs syntax, lint, red-team, demo, and judge tests ([`.github/workflows/ci.yml`](./.github/workflows/ci.yml)) |

---

## 6. Workflow Diagrams & Screenshots

### Full Dify Workflow Canvas
![Full Dify Workflow](./docs/visuals/workflow_overview.jpg)

### Tavily Research Pipeline & Research Quality Gate
![Tavily Research Pipeline](./docs/visuals/workflow_research.jpg)

### Independent QA, Bounded Revision & Veto Gates
![QA & Veto Gates](./docs/visuals/workflow_qa_gates.jpg)

### Executive Synthesis, Report Validation & Human Approval
![Executive Synthesis & Outputs](./docs/visuals/workflow_outputs.jpg)

---

## 7. Live Demo & Access Limitations

- **Live Dify Cloud Web App:** [**https://udify.app/workflow/CB6tdUgB3DI8Lu1l**](https://udify.app/workflow/CB6tdUgB3DI8Lu1l)
- **Usage & Quota Notice:** This public demo is provided strictly for competition evaluation and manual testing. Executing it consumes external API and model quotas and is **subject to availability and usage limits**. It does not currently enforce end-user authentication or per-user rate limiting.

---

## 8. Judge Testing Guide & Documentation

- **Judge Testing Guide:** [`docs/judge-testing-guide.md`](./docs/judge-testing-guide.md)
- **11 Reproducible Scenarios (Offline Mock):** [`docs/judge-scenarios.md`](./docs/judge-scenarios.md)
- **Technical Architecture PDF (v3.3):** [`docs/Universal_AI_Workforce_v3_Technical_Architecture.pdf`](./docs/Universal_AI_Workforce_v3_Technical_Architecture.pdf)
- **Project Overview PDF:** [`docs/Universal_AI_Workforce_v3_Project_Overview.pdf`](./docs/Universal_AI_Workforce_v3_Project_Overview.pdf)
- **Championship Presentation PDF:** [`docs/Universal_AI_Workforce_Championship_Presentation.pdf`](./docs/Universal_AI_Workforce_Championship_Presentation.pdf)
- **Live Dify Cloud Run Evidence:** [`docs/live-dify-run-cybersecurity-morocco.md`](./docs/live-dify-run-cybersecurity-morocco.md)

---

## 9. Installation & Execution

### Option A: Import into Dify Cloud (Recommended for Live Research)
1. Open **Dify Studio** → **Import DSL file**.
2. Upload [`workflows/universal_ai_workforce.yml`](./workflows/universal_ai_workforce.yml).
3. In **Environment Variables**, set `TAVILY_API_KEY` (stored as a secret — never commit keys to Git).
4. Configure your reachable LLM provider (e.g., Gemini, Groq, or OpenAI).
5. Run with [`examples/judge_cybersecurity_morocco.json`](./examples/judge_cybersecurity_morocco.json).

### Option B: Local Python Verification & Runner
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Offline governance & regression suite (no API key needed)
python scripts/lint_workflow.py
python scripts/redteam.py
python scripts/demo_run.py
python scripts/judge_demo.py

# Single local mock run (clearly tagged SIMULATED / MOCK)
python scripts/run_workflow.py --file workflows/universal_ai_workforce_medical_clinic.yml --provider mock --inputs examples/judge_cybersecurity_morocco.json --out runs/judge_mock
```

Copy [`.env.example`](./.env.example) to `.env` if you run local OpenAI-compatible tests. `.env` is ignored by Git.

---

## 10. Example Inputs & Documented Results

- **Primary Competition Demo:** [`examples/judge_cybersecurity_morocco.json`](./examples/judge_cybersecurity_morocco.json) — Cybersecurity Readiness Service for Moroccan SMEs.
- **Additional Examples:** [`examples/clinic_input.json`](./examples/clinic_input.json), [`examples/saas_input.json`](./examples/saas_input.json), and historical clinic docs in [`docs/medical-clinic-demo/`](./docs/medical-clinic-demo/).
- **Documented Live Run (`v3.0.0`):** `research_status: PARTIAL`, `source_count: 5`, `qa_pass: true`, `report_valid: true`, `semantic_claims_verified: false`, `human_approval_declared: false`, `needs_verification_markers: 11`, output status `DRAFT - AWAITING HUMAN APPROVAL` ([full log](./docs/live-dify-run-cybersecurity-morocco.md)).

![Live Dify Cloud Run](./docs/visuals/live_run_01.jpg)

---

## 11. Known Limitations

- **Deterministic ≠ Semantic Verification:** Report validation checks structure, Source IDs, URLs, error markers, and new numbers—it does **not** semantically verify factual truth (`semantic_claims_verified: false`).
- **Tavily Relevance ≠ Truth:** Web results can be incomplete, regional, or stale.
- **Operator-Declared Approval:** Human approval currently relies on an input declaration rather than authenticated identity/RBAC sign-off.
- **Post-QA Stages:** Growth (Stage 6) and Executive Synthesis (Stage 7) run after QA; they are checked by the deterministic Report Validation Gate rather than re-audited by the QA LLM.
- **Not Yet SaaS-Ready:** Multi-tenancy, user authentication, billing, usage metering, and formal data retention/deletion policies are not implemented.

---

## 12. Team

- **Badre Ben Rabbar** — Digital Infrastructure | Systems & Networks
- **Anas Ramin** — Data Science | Python • SQL • Power BI

---

## 13. License & Usage Status

**All Rights Reserved — No Open-Source License Granted.**  
This repository is published publicly as a technical showcase and competition submission. No `LICENSE` file is currently included, which means no permission is granted to copy, modify, redistribute, or use this code or workflow commercially without written authorization from the authors.
