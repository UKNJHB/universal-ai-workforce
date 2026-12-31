# Judge Testing Guide — Universal AI Workforce v3.0

## 1. Live Web Application (Zero Setup)
- **Live Dify App:** https://udify.app/workflow/jWyIFM4ctM0cZtUv
- **Recommended Test Input:** Use the Cybersecurity Readiness & Awareness Sprint for Moroccan SMEs from `examples/judge_cybersecurity_morocco.json`.
- **Expected Behaviour:** The workflow executes 3 Tavily searches, builds a Sources Registry (`S01`, `S02`, ...), runs independent QA, and outputs a structured report with `DRAFT - AWAITING HUMAN APPROVAL` by default.

## 2. Reproducible Local Control Tests (Offline, No API Key Required)
Run the automated judge test suite:
```bash
python scripts/lint_workflow.py
python scripts/redteam.py
python scripts/demo_run.py
python scripts/judge_demo.py
```

## 3. Running a Single Local Workflow (Mock vs Live Tavily)
- **Offline Mock Mode (clearly tagged `SIMULATED / MOCK`):**
  ```bash
  python scripts/run_workflow.py --research-provider mock --provider mock --inputs examples/judge_cybersecurity_morocco.json --out runs/judge_mock
  ```
- **Live Tavily + OpenAI-Compatible Mode:**
  ```bash
  export TAVILY_API_KEY="tvly-your-key"
  export OPENAI_API_KEY="sk-your-key"
  python scripts/run_workflow.py --research-provider tavily --provider openai --model gpt-4o-mini --inputs examples/judge_cybersecurity_morocco.json --out runs/judge_live
  ```
