# Universal AI Workforce

## Live Interactive Prototype

> Test it immediately with zero setup: [Launch Universal AI Workforce on Dify Cloud](https://udify.app/workflow/jWyIFM4ctM0cZtUv)

---

## Overview: Your 7-Agent Autonomous AI Team

Instead of hiring unreliable staff or fragmented freelancers, **Universal AI Workforce** lets any founder deploy **7 specialized AI employees** working in harmony under strict adversarial QA governance - turning any startup, SaaS, hardware, NGO, or local business idea into a verified, risk-checked execution plan.

### The 7 AI Employees

1. **Ops Planner:** Scopes objectives, constraints, and operational guardrails from the project goal, context, and selected domain profile.
2. **Market & Solutions Researcher:** Gathers domain context, tags unverified claims with `[NEEDS VERIFICATION]`, and ends with an Evidence Ledger table (`Claim | Source | Status`).
3. **Business & Strategy Planner:** Translates research into prioritized, realistic strategic options.
4. **Execution Builder:** Produces concrete, step-by-step implementation plans.
5. **Independent QA Auditor (Hard PASS/FAIL Veto):** Emits a structured verdict line `QA_VERDICT_JSON: {"qa_pass": true}` or `{"qa_pass": false}`. A deterministic gate blocks anything that is not an unambiguous exact pass. A failed plan gets exactly one bounded revision round and one final re-audit.
6. **Growth & Marketing:** Drafts launch and visibility assets (only executed if QA passes).
7. **Executive Synthesizer:** Compiles a decision-ready Markdown report with `QA Verdict (PASS/FAIL)`, `Audit Findings & Unverified Claims`, `Execution Plan`, and a `Human-in-the-Loop Approval Checklist`.

---

## Fail-Closed Safety Design (v2.1)

| Control | Implementation | Behaviour |
| :--- | :--- | :--- |
| Domain Profile | `domain_profile_node` code node | Maps the Start selector to a deterministic sector guardrail pack (Healthcare, NGO, SaaS, Hardware, or General) and appends operator constraints. |
| QA Veto Gate | `qa_veto_gate` if-else node | TRUE only when `stage_5_qa.text` starts with the exact `QA_VERDICT_JSON: {"qa_pass": true}` line AND contains neither `"qa_pass": false` nor `FAIL`. |
| Bounded revision loop | `revision_agent` plus `stage_5b_qa` plus `qa_veto_gate_2` | A failed audit triggers exactly one revision round and one final re-review. The second gate can approve or block but never loop again. |
| Upstream Error Gate | `upstream_error_gate` if-else node | TRUE when any of Stage 1 to Stage 4 returned an `[ERROR - STAGE ...` default text. Blocks without depending on the QA model. |
| Fail-closed auditor defaults | `stage_5_qa` and `stage_5b_qa` default-value | Both default to `QA_VERDICT_JSON: {"qa_pass": false}` with all marketing marked NOT APPROVED. |
| Verdict aggregation | `approved_verdict` and `blocked_verdict` aggregators | Always resolve the latest non-empty verdict, so QA failures are never overwritten by older text. |
| Human Approval Gate | `start_node.human_approval` plus `human_approval_gate` | Deterministic exit split: `END: APPROVED DELIVERABLE` only when the operator explicitly declared `APPROVED BY HUMAN OPERATOR`; otherwise `END: DRAFT - AWAITING HUMAN APPROVAL`. |
| Publication status and audit receipt | `publication_status_node` code node | Computes `publication_status` from the verdict and the human declaration, and emits an `audit_receipt` JSON (path, gate names, marker counts). A human declaration can never authorize a failing or blocked run. |
| Context isolation | Edges and prompt variables | Every stage reads only its declared inputs; no conversation history flows sideways. |

Workflow shape: 23 nodes (1 start, 9 llm, 4 if-else gates, 3 variable aggregators, 4 code nodes, 2 end nodes) and 24 edges.

| Path | End node | Outputs |
| :--- | :--- | :--- |
| Approved, authorized | `end_node` | `final_report`, `qa_status`, `evidence_ledger`, `publication_status`, `audit_receipt` |
| Approved, draft only | `end_node_draft` | same payload, `publication_status` stays `DRAFT - AWAITING HUMAN APPROVAL` |
| Blocked | `end_node_blocked` | `blocked_qa_status`, `execution_plan`, `evidence_ledger`, `audit_receipt` |

---

## Real-World Validations & Use Cases

1. **Healthcare Clinic Operations (Included Reference Case Study):**
   Automated clinic planning, compliance/QA auditing, and gated launch workflow for a general medical clinic in Laayoune, Morocco - preventing fabricated services, pricing, or medical claims.
2. **NOOR Smart Glasses (Assistive Hardware - Morocco):**
   Live stress-test where the QA Auditor issued a `FAIL` verdict due to missing bench-test benchmarks and unverified NGO commitments, successfully blocking premature launch copy.
3. **Morocco Cyber Security (MCS) Weekly Threat Intelligence:**
   Scheduled weekly multi-agent briefing pipeline tracking global CVEs / CISA KEV and Moroccan DGSSI bulletins with strict fact-checking.

---

## Quick Start: Run Locally or on Dify Cloud

### Option A: Run Locally with the Built-in Runner (zero setup, offline)

The repository ships a local runner that executes the real workflow graph from the YAML - deterministic gates, code nodes, aggregators, end nodes - with a pluggable LLM layer:

```bash
python scripts/run_workflow.py --provider mock --inputs examples/clinic_input.json --out runs/clinic_pass
```

Provider options:

| Provider | Command | Notes |
| :--- | :--- | :--- |
| `mock` | `--provider mock` | Offline scripted responses for tests and demos. Supports `MOCK_QA=PASS|FAIL`, `MOCK_QA_RAW`, `MOCK_FAIL_STAGE`, `MOCK_QA2`. |
| `ollama` | `--provider ollama --ollama-base-url http://localhost:11434 --model llama3.2:3b` | Real local models through the Ollama chat API. |
| `openai` | `--provider openai --openai-base-url <url> --api-key <key> --model <model>` | Any OpenAI compatible endpoint (Groq, OpenRouter, Gemini compatible, local vLLM). |

### Option B: Run all seven scenarios with the demo script

```bash
python scripts/demo_run.py
```

It prints a summary table (path, end node, publication status, blocking gate, domain profile) and writes per-scenario artifacts under `runs/demo/`.

### Option C: Import into Dify Cloud

1. Open Dify Cloud, go to Studio, and choose Import DSL file.
2. Upload [`./workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml).
3. Click Run, fill in `Project Goal`, optional context fields, and keep `Human Approval Declaration` at `PENDING - DRAFT ONLY` until a human signs off.

### Option D: Run 100% Locally with Ollama inside Dify

1. Install and start Ollama:
   ```bash
   ollama pull llama3.2:3b
   ollama serve
   ```
   If Dify runs in Docker Compose and Ollama runs on your host, set `OLLAMA_HOST=0.0.0.0:11434` and use `http://host.docker.internal:11434` as the Ollama Base URL in Dify (Settings, Model Provider, Ollama).
2. Import the workflow YAML into Dify Studio and run.

---

## One-Command Bulk Model Switcher (`scripts/switch_model.py`)

When API tokens or rate limits run out, switch the `provider` and `model` across all 9 LLM nodes simultaneously:

```bash
python scripts/switch_model.py --provider openrouter --model meta-llama/llama-3.3-70b-instruct:free --backup --sanitize-defaults
```

Options: `--backup` writes a `.bak` copy first, `--dry-run` reports the change without writing, and `--sanitize-defaults` rewrites stale provider references inside default error messages (the QA defaults keep their fail-closed verdict line).

---

## Safety Linter (`scripts/lint_workflow.py`)

Static verification of the workflow contract. The linter fails with exit code 1 if any guarantee breaks, so it can gate pull requests:

```bash
python scripts/lint_workflow.py
```

295 checks covering structure, retry and default policy, context isolation per stage, word budgets, temperatures, fail-closed defaults, both QA veto gates, the upstream gate, aggregator wiring, code node outputs, the human approval gate, end node contracts, and the Start variables.

---

## Offline Red-Team Simulation (`scripts/redteam.py`)

Runs adversarial verdict scenarios against the real gate definitions in the YAML and simulates routing without any model call:

```bash
python scripts/redteam.py
```

Cases include clean pass, pass with findings, pass containing the FAIL word, pass containing the false token, explicit fail, malformed, empty, lowercase, spacing broken, prefixed verdict, the Stage 5 and re-review error defaults, human approval attempts on blocked runs, and each upstream error marker.

---

## Real Model Run on Ollama (verified offline)

The workflow was executed end to end with a real local model: Ollama 0.40.26 plus `qwen2.5:0.5b` (about 380 MB, chosen to fit the 2 GB sandbox memory; `llama3.2:1b` was tried first and got OOM-killed). Command:

```bash
python scripts/run_workflow.py --provider ollama --ollama-base-url http://localhost:11434 --model qwen2.5:0.5b --timeout 300 --inputs examples/clinic_input.json --out runs/ollama_clinic_v2
```

Result: the run walked the real graph. The small model wrote its QA verdict inside a markdown code fence instead of the exact contract line, the deterministic gate refused it, the bounded revision round ran, the re-review repeated the same format error, and the run ended at `MARKETING BLOCKED BY QA GATE`. That is the fail-closed design working against a real weak model: no prompt content can talk a rule-based gate out of a block.

Runner options added for local models: `--num-ctx` (context size override), `--timeout` (per request timeout), and the node temperature is passed to Ollama through `options.temperature`.

---

## Visuals and Report

| File | Description |
| :--- | :--- |
| [`./docs/visuals/infographic.pdf`](./docs/visuals/infographic.pdf) | One-page infographic: pipeline, gates, controls, domain profiles |
| [`./docs/visuals/infographic.html`](./docs/visuals/infographic.html) | Infographic source |
| [`./docs/Universal_AI_Workforce_Report_AR.pdf`](./docs/Universal_AI_Workforce_Report_AR.pdf) | Illustrated Arabic report covering the project and the v2.1 additions |
| [`./docs/visuals/build_report_pdf.py`](./docs/visuals/build_report_pdf.py) | Generator for the Arabic report PDF |
| [`./docs/visuals/img/cover.jpg`](./docs/visuals/img/cover.jpg) | Cover art: seven agents feeding a shield gate |
| [`./docs/visuals/img/gates.jpg`](./docs/visuals/img/gates.jpg) | Deterministic gate illustration |
| [`./docs/visuals/img/human.jpg`](./docs/visuals/img/human.jpg) | Human approval gate illustration |
| [`./docs/visuals/img/ledger.jpg`](./docs/visuals/img/ledger.jpg) | Evidence ledger illustration |
| [`./docs/visuals/img/team.jpg`](./docs/visuals/img/team.jpg) | The seven-agent team illustration |

---

## Requirements

```bash
pip install pyyaml
```

---

## Repository Structure

| Path | Description |
| :--- | :--- |
| [`./workflows/universal_ai_workforce_medical_clinic.yml`](./workflows/universal_ai_workforce_medical_clinic.yml) | Domain-agnostic 7-agent Dify Workflow DSL YAML with deterministic gates, bounded revision loop, and human approval gate |
| [`./scripts/run_workflow.py`](./scripts/run_workflow.py) | Local runner for the workflow YAML with mock, Ollama, and OpenAI compatible providers |
| [`./scripts/demo_run.py`](./scripts/demo_run.py) | Seven-scenario demo producing per-scenario artifacts under `runs/demo` |
| [`./scripts/switch_model.py`](./scripts/switch_model.py) | CLI tool to bulk-update `provider` and `model` across all LLM nodes |
| [`./scripts/lint_workflow.py`](./scripts/lint_workflow.py) | Static safety linter for the workflow contract |
| [`./scripts/redteam.py`](./scripts/redteam.py) | Offline adversarial simulation of the deterministic gates |
| [`./examples/clinic_input.json`](./examples/clinic_input.json) | Ready-to-run Start inputs for the clinic reference case |
| [`./examples/saas_input.json`](./examples/saas_input.json) | Ready-to-run Start inputs for a SaaS domain profile run |
| [`./docs/medical-clinic-demo/WORKFLOW_DIAGRAM.md`](./docs/medical-clinic-demo/WORKFLOW_DIAGRAM.md) | Visual Mermaid diagram and stage-by-stage specifications |
| [`./docs/medical-clinic-demo/SAMPLE_INPUT.md`](./docs/medical-clinic-demo/SAMPLE_INPUT.md) | Sample input payload for the Laayoune medical clinic case study |
| [`./docs/medical-clinic-demo/SAMPLE_FINAL_REPORT.md`](./docs/medical-clinic-demo/SAMPLE_FINAL_REPORT.md) | Expected structure of the synthesized executive report |
| [`./docs/medical-clinic-demo/VALIDATION_CHECKLIST.md`](./docs/medical-clinic-demo/VALIDATION_CHECKLIST.md) | Pre-import and post-import QA verification checklist |
| [`./CHANGELOG.md`](./CHANGELOG.md) | Release history |
| `.gitignore` | Excludes `.env`, `.vscode/`, `.DS_Store`, `Thumbs.db`, `*.zip`, and `runs/` |
