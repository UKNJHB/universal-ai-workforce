# Universal AI Workforce v3.0

> **Live Interactive Prototype (Dify Cloud):** [**Launch Universal AI Workforce**](https://udify.app/workflow/jWyIFM4ctM0cZtUv)  
> **Judge Testing Kit:** [**Judge Testing Guide**](./docs/judge-testing-guide.md) | [**11 Reproducible Scenarios**](./docs/judge-scenarios.md) | [**Project Overview PDF**](./docs/Universal_AI_Workforce_v3_Project_Overview.pdf)

**Universal AI Workforce** turns a project idea into an **evidence-linked execution plan**—and shows exactly why that plan is **approved, revised, or blocked**.

```text
EVIDENCE (Tavily) → ANALYSIS (7 AI Roles) → INDEPENDENT QA (Veto Gate) → GOVERNED DECISION (Human Approval)
```

---

## What Makes It Accountable (v3.0)

1. **Live Web Research (Tavily):** Three independent searches (`Market`, `Competitors`, `Pricing`) using `POST https://api.tavily.com/search` with secure `TAVILY_API_KEY` environment credentials.
2. **Normalized Sources Registry:** Every retrieved URL is deduplicated, assigned a stable ID (`S01`, `S02`, ...), and tracked with category, domain, snippet, publication date, retrieval timestamp, and relevance score.
3. **Evidence-Aware Claim Classification:** Distinguishes `SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, `CONFLICTING`, `STALE`, and `SUPPLIED` claims.
4. **Fail-Closed Research Quality Gate:** Blocks runs with zero usable sources (`FAILED`) before downstream analysis; allows `COMPLETE` or `PARTIAL` (with explicit warnings).
5. **Independent QA & Bounded Revision:** An adversarial QA Auditor emits `QA_VERDICT_JSON: {"qa_pass": true|false}`. One bounded revision is allowed; a second failure routes to `MARKETING BLOCKED BY QA GATE`.
6. **Human Authority:** Even a passing plan remains `DRAFT - AWAITING HUMAN APPROVAL` until explicitly authorized.

---

## Architecture (32 Nodes, 34 Edges)

| Node Type | Count | Role |
|---|---:|---|
| Start | 1 | Captures `project_goal`, `project_context`, `search_keywords`, `domain_profile`, `human_approval` |
| Code | 5 | `domain_profile_node`, `search_query_builder`, `sources_registry_node`, `publication_status_node`, `blocked_receipt_node` |
| HTTP Request | 3 | `tavily_market_search`, `tavily_competitor_search`, `tavily_pricing_search` |
| LLM | 9 | 7 core AI roles + 1 bounded `revision_agent` + 1 `stage_5b_qa` re-reviewer |
| If/Else | 6 | `research_quality_gate`, `upstream_error_gate`, `qa_veto_gate`, `qa_veto_gate_2`, `human_approval_gate` |
| Variable Aggregator | 4 | `approved_verdict`, `blocked_verdict`, `blocked_plan` |
| End | 4 | `end_node` (Authorized), `end_node_draft` (Draft), `end_node_blocked` (Blocked) |
| **Total** | **32** | **34 edges** |

---

## Quick Start: Live Dify Cloud vs. Local Runner

### Option A: Dify Cloud (Live Tavily Research)
1. Import [`./workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml) into **Dify Studio**.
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
python scripts/lint_workflow.py   # 309/309 graph & data-flow invariants
python scripts/redteam.py         # Adversarial & fail-closed governance tests
python scripts/demo_run.py        # 7 end-to-end workflow scenarios
python scripts/judge_demo.py      # 11 Judge Testing Kit scenarios (offline mock)
```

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

## Known Limitations
- Web search results can be incomplete, regional, or stale; Tavily relevance scores are **not** truth scores.
- The system provides structured decision support and auditability—it does not independently guarantee factual truth or execute business operations.
