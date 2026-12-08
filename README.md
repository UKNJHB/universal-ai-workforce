# Universal AI Workforce

## Live Interactive Prototype

> **Test it immediately with zero setup:** [**Launch Universal AI Workforce on Dify Cloud**](https://udify.app/workflow/Ssb5nu1hhlTTr6qg)

---

## Overview: Your 7-Agent Autonomous AI Team

Instead of hiring unreliable staff or fragmented freelancers, **Universal AI Workforce** lets any founder deploy **7 specialized AI employees** working in harmony under strict adversarial QA governance—turning any startup, SaaS, hardware, NGO, or local business idea into a verified, risk-checked execution plan.

### The 7 AI Employees
1. **Ops Planner:** Scopes objectives, constraints, and operational guardrails.
2. **Market & Solutions Researcher:** Gathers domain context and tags unverified claims with `[NEEDS VERIFICATION]`.
3. **Business Strategist:** Translates research into prioritized, realistic strategic options.
4. **Execution Builder:** Produces concrete, step-by-step implementation plans.
5. **Independent QA Auditor (Hard PASS/FAIL Veto):** Evaluates upstream outputs against strict evidence and compliance criteria. An `IF/ELSE` **QA Veto Gate** automatically blocks downstream Marketing/Launch if `qa_status` is `FAIL`, routing directly to `MARKETING BLOCKED BY QA GATE`.
6. **Growth & Marketing:** Drafts launch and visibility assets (only executed if QA passes).
7. **Executive Synthesizer:** Compiles a decision-ready Markdown report starting with `QA Verdict (PASS/FAIL)`, `Audit Findings & Unverified Claims`, `Execution Plan`, and a `Human-in-the-Loop Approval Checklist`.

---

## Real-World Validations & Use Cases

1. **Healthcare Clinic Operations (Included Reference Case Study):**
   Automated clinic planning, compliance/QA auditing, and gated launch workflow for a general medical clinic in Laâyoune, Morocco—preventing fabricated services, pricing, or medical claims.
2. **NOOR Smart Glasses (Assistive Hardware — Morocco):**
   Live stress-test where the QA Auditor issued a **`FAIL`** verdict due to missing bench-test benchmarks and unverified NGO commitments, successfully blocking premature launch copy.
3. **Morocco Cyber Security (MCS) Weekly Threat Intelligence:**
   Scheduled weekly multi-agent briefing pipeline tracking global CVEs / CISA KEV and Moroccan DGSSI bulletins with strict fact-checking.

---

## Quick Start: Dify Cloud & Local Ollama Setup

### Option A: Import into Dify Cloud (Fastest)
1. Open **Dify Cloud** → **Studio** → **Import DSL file**.
2. Upload [`./workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml).
3. Click **Run**, fill in `Project Goal`, optional `Project Context, Budget & Reference Links`, and select your `AI Workforce Engine`.

### Option B: Run 100% Locally with Ollama
1. Install and start Ollama:
   ```bash
   ollama pull llama3.2:3b
   ollama serve
   ```
   > **Docker note:** If Dify runs in Docker Compose and Ollama runs on your host, set `OLLAMA_HOST=0.0.0.0:11434` and use `http://host.docker.internal:11434` as the Ollama Base URL in Dify (**Settings → Model Provider → Ollama**).
2. Import [`./workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml) into Dify Studio and run.

---

## One-Command Bulk Model Switcher (`scripts/switch_model.py`)

When API tokens or rate limits run out, switch the `provider` and `model` across all 7 AI Employee nodes simultaneously:

```bash
python scripts/switch_model.py --provider openrouter --model meta-llama/llama-3.3-70b-instruct:free
```

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`./workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml) | Domain-agnostic 7-agent Dify Workflow DSL YAML with Hard QA Veto Gate |
| [`./scripts/switch_model.py`](./scripts/switch_model.py) | CLI tool to bulk-update `provider` and `model` across all 7 LLM nodes |
| [`./docs/medical-clinic-demo/WORKFLOW_DIAGRAM.md`](./docs/medical-clinic-demo/WORKFLOW_DIAGRAM.md) | Visual Mermaid diagram and stage-by-stage specifications |
| [`./docs/medical-clinic-demo/SAMPLE_INPUT.md`](./docs/medical-clinic-demo/SAMPLE_INPUT.md) | Sample input payload for the Laâyoune medical clinic case study |
| [`./docs/medical-clinic-demo/SAMPLE_FINAL_REPORT.md`](./docs/medical-clinic-demo/SAMPLE_FINAL_REPORT.md) | Expected structure of the synthesized executive report |
| [`./docs/medical-clinic-demo/VALIDATION_CHECKLIST.md`](./docs/medical-clinic-demo/VALIDATION_CHECKLIST.md) | Pre-import and post-import QA verification checklist |
| `.gitignore` | Excludes `.env`, `.vscode/`, `.DS_Store`, `Thumbs.db`, and `*.zip` |
