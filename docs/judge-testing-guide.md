# Judge Testing Guide — Universal AI Workforce v3.3

## 1. Self-Hosted / Dify Studio Import
- **Workflow DSL:** Import [`workflows/universal_ai_workforce.yml`](../workflows/universal_ai_workforce.yml) into your own Dify workspace and configure `TAVILY_API_KEY` as a secret Environment Variable. *(No public execution link is exposed.)*
- **Recommended Test Input:** Use the Cybersecurity Readiness & Awareness Sprint for Moroccan SMEs from [`examples/judge_cybersecurity_morocco.json`](../examples/judge_cybersecurity_morocco.json).
- **Expected Behaviour:** The workflow executes 3 Tavily searches (`Market`, `Competitors`, `Pricing`), builds a normalized Sources Registry (`S01`, `S02`, ...), runs independent QA, validates the report deterministically, and outputs `DRAFT - AWAITING HUMAN APPROVAL` by default.
- **Note on Limitations:** A `qa_pass: true` verdict and passing report validation confirm structural/governance checks—they do **not** establish factual truth (`semantic_claims_verified: false`).

## 2. Reproducible Local Control Tests (Offline, No API Key Required)
Install the single direct runtime dependency first:
```bash
pip install -r requirements.txt
```
Then run the automated test suite:
```bash
python scripts/lint_workflow.py
python scripts/redteam.py
python scripts/demo_run.py
python scripts/judge_demo.py
```

## 3. Running a Single Local Workflow
- **Offline Mock Mode (clearly tagged `SIMULATED / MOCK`):**
  ```bash
  python scripts/run_workflow.py --file workflows/universal_ai_workforce_medical_clinic.yml --provider mock --inputs examples/judge_cybersecurity_morocco.json --out runs/judge_mock
  ```
- **Live OpenAI-Compatible Mode:**
  ```bash
  export OPENAI_API_KEY="sk-your-key"
  python scripts/run_workflow.py --file workflows/universal_ai_workforce_medical_clinic.yml --provider openai --model gpt-4o-mini --inputs examples/judge_cybersecurity_morocco.json --out runs/judge_live
  ```
  *(Note: For full live Tavily + v3.3 execution with branch-safe blocked bridges, import [`workflows/universal_ai_workforce.yml`](../workflows/universal_ai_workforce.yml) into Dify Studio and configure `TAVILY_API_KEY` as a secret Environment Variable.)*
