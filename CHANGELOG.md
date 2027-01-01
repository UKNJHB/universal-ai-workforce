# Changelog

## v3.3.0 - Current Source of Truth (Branch-Safe Blocked Path & Secret Hygiene)

### Architecture (`workflows/universal_ai_workforce.yml`)
- **35 nodes, 37 edges:** `1 start`, `5 code`, `3 http-request`, `9 llm`, `6 if-else`, `7 variable-aggregator`, `4 end`.
- Added three branch-safe Variable Aggregator bridges on the blocked path (`blocked_evidence`, `blocked_strategy`, `blocked_execution`) so `blocked_receipt_node` and `end_node_blocked` never reference skipped nodes directly.
- Added `SUPPLIED_ONLY` research fallback status in `sources_registry_node` when Tavily searches fail but operator-supplied URLs exist, plus capped registry/ledger outputs (`sources_json_capped`, `evidence_ledger_seed_capped`).
- Globally unique End output variable names across all 4 End nodes (`approved_*`, `draft_*`, `blocked_*`, `invalid_*`).
- `TAVILY_API_KEY` stored as an empty Dify secret environment variable (`value: ''`, `value_type: secret`).

### Repository Security, Hygiene & Documentation
- Untracked committed bytecode files (`scripts/__pycache__/*.pyc`) and hardened `.gitignore`.
- Added `requirements.txt` (`PyYAML>=6.0,<7.0`) and updated `.github/workflows/ci.yml` to install from `requirements.txt` and run `python -m py_compile scripts/*.py`.
- Standardized canonical team name to **Anas Ramin** across active markdown documentation.
- Rebuilt `README.md` with clear architecture counts, public demo quota warning, honest limitations, and explicit "no open-source license granted" usage notice (no `LICENSE` file added).
- Added `docs/Universal_AI_Workforce_v3_Technical_Architecture.pdf`.

## v3.0.0 - Tavily Web Research, Report Validation Gate & Judge Testing Kit

- Added 6-node Tavily research chain (`search_query_builder`, `tavily_market_search`, `tavily_competitor_search`, `tavily_pricing_search`, `sources_registry_node`, `research_quality_gate`) between Stage 1 and Stage 2.
- Added `Cybersecurity Services` domain profile, `approved_plan` aggregator, `report_validation_gate`, and `end_node_report_blocked` (32 nodes, 34 edges in `workflows/universal_ai_workforce_medical_clinic.yml` — retained as a v3.0 reference workflow).
- Strengthened `publication_status_node` to check required sections, Evidence Ledger markers, Source IDs, URLs, and newly introduced numbers (`semantic_claims_verified: false`).
- Added Judge Testing Kit (`docs/judge-testing-guide.md`, `docs/judge-scenarios.md`, `scripts/judge_demo.py`, `examples/judge_cybersecurity_morocco.json`), `.env.example`, and GitHub Actions CI.
- Added Dify workflow screenshots, live Dify Cloud run evidence, Project Overview PDF, and Create AI Agents Championship presentation PDF.

## v2.1.0 - Structured verdicts, revision loop, human approval gate (Historical)

### Structured QA verdict contract (A1)

- Stage 5 and the new re-review node emit `QA_VERDICT_JSON: {"qa_pass": true}` or `{"qa_pass": false}` on line 1.
- Both QA veto gates now require the exact pass line as a prefix, reject the false token, and reject the word FAIL. Malformed, empty, lowercase, prefixed, or spacing-broken verdicts never pass.

### Bounded revision loop (A3)

- New `revision_agent` node: one rewrite round that fixes every QA finding, 900 word cap, temperature 0.3.
- New `stage_5b_qa` re-audit node with the same structured verdict contract, temperature 0.1.
- New `qa_veto_gate_2`: approves or blocks the revised plan, with no branch back into revision. A run can never loop.

### Domain Profiles Pack (B1)

- New `domain_profile_node` code node maps the Start selector to deterministic guardrails for Healthcare Clinic, NGO / Nonprofit, SaaS / Software, Hardware / Assistive Devices, or General, appending operator constraints.
- Start node gains `domain_profile` and `verified_sources` variables; `domain_constraints` is passed through the code node.

### Verified Sources pack (B2)

- New optional `verified_sources` input carries operator supplied facts, URLs, or document excerpts forward as the Stage 1 Supplied Public URLs / Verified Facts section.
- Stage 2 may mark a ledger claim `SUPPLIED` only when it is supported by that pack.

### Deterministic Human Approval Gate (A2)

- New `human_approval` Start select (`PENDING - DRAFT ONLY` by default).
- New `human_approval_gate` if-else node splits the approved path into `END: APPROVED DELIVERABLE` and `END: DRAFT - AWAITING HUMAN APPROVAL`.
- New `publication_status_node` code node computes `publication_status` (`AUTHORIZED_BY_HUMAN_OPERATOR`, `DRAFT - AWAITING HUMAN APPROVAL`, `NOT APPROVED - QA FAILED`). A human declaration can never authorize a failing or blocked verdict.

### Audit receipts (B3)

- New `audit_receipt` JSON output on every end node: path, blocking gate name, domain profile, approval flag, and marker counts.
- New `blocked_receipt_node` computes the blocked-path receipt and identifies whether `upstream_error_gate` or `qa_veto_gate_2` blocked the run.

### Aggregators

- New `approved_verdict`, `blocked_verdict`, and `blocked_plan` variable aggregators always resolve the latest non-empty verdict or plan, so an old passing verdict can never mask a failed re-review.

### Local runner and demo (C)

- New `scripts/run_workflow.py`: executes the real workflow graph from YAML with mock, Ollama, or OpenAI compatible providers; writes `outputs.json`, `node_outputs.json`, `report.md` or `blocked_summary.md`.
- New `scripts/demo_run.py`: seven scenarios printing a summary table and writing artifacts under `runs/demo/`.
- New `examples/clinic_input.json` and `examples/saas_input.json` ready-to-run inputs.

### Tooling updates

- `lint_workflow.py` extended to 295 checks covering the new gates, aggregators, code nodes, human approval gate, and end contracts.
- `redteam.py` extended to 21 routing cases, 11 structural invariants, and 3 publication status cases.
- `.gitignore` adds `runs/`.

### Real-model validation and visuals

- Verified a complete offline run with Ollama 0.40.26 and `qwen2.5:0.5b`: the small model wrapped its verdict in a code fence, both QA gates refused it, and the run ended at the blocked end node.
- QA prompt contract hardened: the verdict line must be the first output with no markdown fences, no quotes, and no heading before it.
- `run_workflow.py`: added `--num-ctx` and `--timeout`, temperature now passed to Ollama through `options.temperature`.
- Added `docs/visuals/` (infographic source and PDF, five illustrations) and `docs/Universal_AI_Workforce_Report_AR.pdf` with `docs/visuals/build_report_pdf.py`.

### Workflow shape

- 23 nodes (1 start, 9 llm, 4 if-else gates, 3 variable aggregators, 4 code nodes, 2 end nodes) and 24 edges.

## v2.0.0 - Fail-closed hardening release

- Rebuilt the QA Veto Gate as a fail-closed rule and added the `upstream_error_gate` node.
- Removed all medical and clinic wording from prompts; added the `domain_constraints` Start variable.
- Stage 2 Evidence Ledger, `lint_workflow.py` (136 checks), `redteam.py` (20 cases), `switch_model.py` options `--backup`, `--dry-run`, `--sanitize-defaults`.
- Documentation rewritten for the v2 architecture.
