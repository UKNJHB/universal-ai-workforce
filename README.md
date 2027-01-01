<div align="center">

# Universal AI Workforce v3.3

**Evidence-Driven Multi-Agent Research, Planning & Governed Execution**  
*From a single objective to a structured, source-linked, QA-reviewed action plan — with human authority at the end.*

[![Live Dify Demo](https://img.shields.io/badge/Live%20Demo-Dify%20Cloud-2563eb?style=for-the-badge)](https://udify.app/workflow/CB6tdUgB3DI8Lu1l)
[![Architecture](https://img.shields.io/badge/Dify%20DSL-35%20Nodes%20%7C%2037%20Edges-7c3aed?style=for-the-badge)](./workflows/universal_ai_workforce.yml)
[![Judge Kit](https://img.shields.io/badge/Judge%20Kit-11%20Scenarios-059669?style=for-the-badge)](./docs/judge-testing-guide.md)
[![Tech Docs](https://img.shields.io/badge/Technical%20Docs-PDF-dc2626?style=for-the-badge)](./docs/Universal_AI_Workforce_v3_Technical_Architecture.pdf)
[![Presentation](https://img.shields.io/badge/Championship-Presentation%20PDF-9333ea?style=for-the-badge)](./docs/Universal_AI_Workforce_Championship_Presentation.pdf)

**Presented at the Create AI Agents Championship**  
**Team:** Badre Ben Rabbar *(Digital Infrastructure | Systems & Networks)* &bull; Anas Ramin *(Data Science | Python • SQL • Power BI)*

</div>

---

## Why Universal AI Workforce?

```text
EVIDENCE (Tavily) → ANALYSIS (7 AI Roles) → INDEPENDENT QA (Veto Gate) → GOVERNED DECISION (Human Approval)
```

Most AI tools generate plausible text. **Universal AI Workforce** makes the plan accountable:
1. **Live Web Research (Tavily):** Three independent searches (`Market`, `Competitors`, `Pricing`) via `POST https://api.tavily.com/search` with secure `TAVILY_API_KEY` environment credentials.
2. **Normalized Sources Registry:** Deduplicates URLs, assigns stable IDs (`S01`, `S02`, ...), and records category, domain, snippet, publication date, retrieval timestamp, and relevance score.
3. **Evidence-Aware Claim Classification:** Distinguishes `SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, `CONFLICTING`, `STALE`, and `SUPPLIED` claims.
4. **Fail-Closed Research Quality Gate:** Blocks runs with zero usable sources (`FAILED`) before downstream analysis; allows `COMPLETE` or `PARTIAL` (with explicit warnings).
5. **Independent QA & Bounded Revision:** An adversarial QA Auditor emits `QA_VERDICT_JSON: {"qa_pass": true|false}`. One bounded revision is allowed; a second failure routes to `MARKETING BLOCKED BY QA GATE`.
6. **Human Authority:** Even a passing plan remains `DRAFT - AWAITING HUMAN APPROVAL` until explicitly authorized by a human operator.

---

## Architecture (35 Nodes, 37 Edges)

| Node Type | Count | Role |
|---|---:|---|
| Start | 1 | Captures `project_goal`, `project_context`, `search_keywords`, `verified_sources`, `domain_profile`, `domain_constraints`, `human_approval`, `ai_engine` |
| Code | 5 | `domain_profile_node`, `search_query_builder`, `sources_registry_node`, `publication_status_node`, `blocked_receipt_node` |
| HTTP Request | 3 | `tavily_market_search`, `tavily_competitor_search`, `tavily_pricing_search` |
| LLM | 9 | 7 core AI roles + 1 bounded `revision_agent` + 1 `stage_5b_qa` re-reviewer |
| If/Else | 6 | `research_quality_gate`, `upstream_error_gate`, `qa_veto_gate`, `qa_veto_gate_2`, `report_validation_gate`, `human_approval_gate` |
| Variable Aggregator | 7 | `approved_verdict`, `approved_plan`, `blocked_verdict`, `blocked_plan`, `blocked_evidence`, `blocked_strategy`, `blocked_execution` |
| End | 4 | `end_node` (Authorized), `end_node_draft` (Draft), `end_node_blocked` (QA/Research Blocked), `end_node_report_blocked` (Report Validation Blocked) |
| **Total** | **35** | **37 edges** |

---

## Workflow Architecture Screenshots

### Full 32-Node Dify Workflow
![Full 32-Node Dify Workflow](./docs/visuals/workflow_overview.jpg)

### Stage 1–4 & Tavily Research Pipeline
![Tavily Research Pipeline](./docs/visuals/workflow_research.jpg)

### Independent QA, Bounded Revision & Veto Gates
![QA & Veto Gates](./docs/visuals/workflow_qa_gates.jpg)

### Executive Synthesis, Report Validation & Human Approval
![Executive Synthesis & Outputs](./docs/visuals/workflow_outputs.jpg)

### Live Dify Cloud Run Verification (Real Tavily Search)
See [**Live Dify Cloud Run — Moroccan SME Cybersecurity**](./docs/live-dify-run-cybersecurity-morocco.md) (`qa_pass: true`, `source_count: 5`, `DRAFT - AWAITING HUMAN APPROVAL`).
![Live Dify Cloud Run](./docs/visuals/live_run_01.jpg)

---

## Quick Start: Live Dify Cloud vs. Local Runner

### Option A: Dify Cloud (Live Tavily Research)
1. Import [`./workflows/universal_ai_workforce.yml`](./workflows/universal_ai_workforce.yml) (**v3.3**) into **Dify Studio**.
2. In **Environment Variables**, set `TAVILY_API_KEY` (secret).
3. Run with [`./examples/judge_cybersecurity_morocco.json`](./examples/judge_cybersecurity_morocco.json).

### Option B: Local Runner (Offline Mock vs. Live Tavily + OpenAI-Compatible)
```bash
# 1. Offline deterministic mode (tagged SIMULATED / MOCK)
python scripts/run_workflow.py --research-provider mock --provider mock --inputs examples/judge_cybersecurity_morocco.json --out runs/judge_mock

# 2. Live Tavily + OpenAI-compatible API
export TAVILY_API_KEY="tvly-your-key"
export OPENAI_API_KEY="sk-your-key"
python scripts/run_workflow.py --research-provider tavily --provider openai --model gpt-4o-mini --inputs examples/judge_cybersecurity_morocco.json --out runs/judge_live
```

### Automated Verification Suite
```bash
python scripts/redteam.py         # Adversarial & fail-closed governance tests
python scripts/demo_run.py        # 7 end-to-end workflow scenarios
python scripts/judge_demo.py      # 11 Judge Testing Kit scenarios (offline mock)
```

---

## Known Limitations
- Web search results can be incomplete, regional, or stale; Tavily relevance scores are **not** truth scores.
- The system provides structured decision support and auditability—it does not independently guarantee factual truth or execute business operations.
