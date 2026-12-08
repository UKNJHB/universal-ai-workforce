# Universal AI Workforce

> **Live Interactive Demo (Dify):** [Run Universal AI Workforce Workflow](https://udify.app/workflow/Ssb5nu1hhlTTr6qg)

**Universal AI Workforce** is a domain-agnostic multi-agent AI governance framework designed to turn raw objectives into verified, execution-ready deliverables—without hallucinated claims, unvetted marketing, or runaway context bloat.

---

## Core Architecture & Governance

Unlike unconstrained agent swarms, Universal AI Workforce enforces a **strict sequential pipeline** with built-in adversarial oversight:

1. **Specialized Sequential Agents:**
   - **Ops Planner:** Scopes objectives, constraints, and operational guardrails.
   - **Sourced Research:** Gathers domain context and flags unverified claims with `[NEEDS VERIFICATION]`.
   - **Business Strategy:** Translates research into prioritized, realistic strategic options.
   - **Execution Planning:** Produces concrete, step-by-step implementation plans.
   - **Executive Synthesis:** Compiles a concise, decision-ready final report (`final_report`) alongside the QA verdict (`qa_status`).
2. **Adversarial Quality Governance (Hard PASS/FAIL Veto):**
   - An independent **QA Auditor Agent** evaluates upstream outputs against strict evidence and compliance criteria.
   - If required verification, benchmarks, or compliance evidence are missing, the QA Auditor issues a hard **`FAIL`** verdict—automatically blocking downstream **Marketing / Launch** agents from generating premature or unsubstantiated public copy.
3. **Structured Human-in-the-Loop (HITL) Gates:**
   - All external-facing communications and launch assets remain in draft / `NOT APPROVED` state until a human reviewer signs off on the QA-cleared package.

---

## Real-World Validations & Use Cases

1. **Healthcare Clinic Operations (Included Reference Workflow):**
   Automated clinic planning, compliance/QA auditing, and gated launch workflow for a general medical clinic in Laâyoune, Morocco—preventing fabricated services, pricing, or medical claims.
2. **NOOR Smart Glasses (Assistive Hardware — Morocco):**
   Live stress-test where the QA Auditor issued a **`FAIL`** verdict due to missing bench-test benchmarks and unverified NGO commitments, successfully blocking premature launch copy.
3. **Morocco Cyber Security (MCS) Weekly Threat Intelligence:**
   Scheduled weekly multi-agent briefing pipeline tracking global CVEs / CISA KEV and Moroccan DGSSI bulletins with strict fact-checking.

---

## Quick Start: Importing & Running the Reference Workflow in Dify

The included reference implementation ([`universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml)) runs 100% locally using **Ollama** (`llama3.2:3b`) and **Dify**.

### Prerequisites
1. **Ollama** installed and running locally:
   ```bash
   ollama pull llama3.2:3b
   ollama serve
   ```
   > **Docker note:** If Dify runs in Docker Compose and Ollama runs on your host machine, set `OLLAMA_HOST=0.0.0.0:11434` on the host and configure Dify's Ollama base URL as `http://host.docker.internal:11434` (Windows/macOS) or your host LAN IP (Linux). Do **not** append `/api` to the URL.
2. **Dify** (Community Edition / Docker Compose or Self-Hosted).

### Step-by-Step Import
1. **Configure Ollama in Dify:**
   - Open Dify Studio → **Settings** → **Model Provider**.
   - Locate **Ollama** (on Dify v1.x+, install `langgenius/ollama/ollama` from the Dify Marketplace if needed).
   - Add your local model (`LLM`, `llama3.2:3b`, Base URL `http://host.docker.internal:11434` or `http://localhost:11434`, Mode `Chat`, Context Size `4096`).
2. **Import the Workflow DSL:**
   - Go to Dify **Studio** → **Import DSL file**.
   - Upload [`./workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml) and click **Import**.
3. **Verify Model Selection:**
   - Open the imported workflow canvas and confirm `llama3.2:3b` is selected on each LLM node (if using the Dify v1.x plugin, re-select `llama3.2:3b` or replace `provider: ollama` with `provider: langgenius/ollama/ollama` in the YAML).
4. **Run the Workflow:**
   - Click **Run** (or **Preview**), enter `Project Goal` and `Clinic Context & Public URLs` (see [`SAMPLE_INPUT.md`](./docs/medical-clinic-demo/SAMPLE_INPUT.md)), and inspect `final_report` and `qa_status`.

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`./workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml) | Importable Dify Workflow DSL YAML (7-stage reference pipeline) |
| [`./docs/medical-clinic-demo/WORKFLOW_DIAGRAM.md`](./docs/medical-clinic-demo/WORKFLOW_DIAGRAM.md) | Visual Mermaid diagram and stage-by-stage specifications |
| [`./docs/medical-clinic-demo/SAMPLE_INPUT.md`](./docs/medical-clinic-demo/SAMPLE_INPUT.md) | Sample input payload for the Laâyoune medical clinic demo |
| [`./docs/medical-clinic-demo/SAMPLE_FINAL_REPORT.md`](./docs/medical-clinic-demo/SAMPLE_FINAL_REPORT.md) | Expected structure of the synthesized executive report |
| [`./docs/medical-clinic-demo/VALIDATION_CHECKLIST.md`](./docs/medical-clinic-demo/VALIDATION_CHECKLIST.md) | Pre-import and post-import QA verification checklist |
| `.gitignore` | Excludes `.env`, `.vscode/`, `.DS_Store`, `Thumbs.db`, and `*.zip` |
