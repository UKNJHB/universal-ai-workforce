"""Scenario demo for the Universal AI Workforce local runner.

Runs seven end-to-end scenarios against the real workflow YAML using the mock
provider, then prints a private summary table of paths and receipts.
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_workflow as runner
import yaml

BASE_INPUTS = {
    "project_goal": "Develop a practical, low-cost digital communication and online visibility improvement plan for a general medical clinic in Laayoune, Morocco. The plan must improve how local patients find accurate clinic contact and appointment information, strengthen patient trust through ethical health communication, and provide a 30-day draft content plan awaiting clinic management approval.",
    "project_context": "Location: Laayoune, Morocco. Organization Type: general medical clinic (primary care). Languages: Arabic and French. Budget Constraint: zero to minimal monthly software spend. Verified Public URLs: none supplied yet.",
    "domain_profile": "Healthcare Clinic",
    "domain_constraints": "",
    "human_approval": "PENDING - DRAFT ONLY",
    "ai_engine": "Primary Engine (Default)",
}


def scenario(name, env_overrides, input_overrides=None):
    for key, value in env_overrides.items():
        os.environ[key] = value
    for key in ("MOCK_QA", "MOCK_QA2", "MOCK_QA_RAW", "MOCK_FAIL_STAGE"):
        if key not in env_overrides:
            os.environ.pop(key, None)
    inputs = dict(BASE_INPUTS)
    if input_overrides:
        inputs.update(input_overrides)
    provider = runner.MockProvider(dict(os.environ))
    return name, inputs, provider


SCENARIOS = [
    scenario("1 approved path, approval pending, stays draft", {}, None),
    scenario("2 approved path, human operator authorized", {}, {"human_approval": "APPROVED BY HUMAN OPERATOR"}),
    scenario("3 first QA fails, revision passes re-review", {"MOCK_QA": "FAIL", "MOCK_QA2": "PASS"}, None),
    scenario("4 first QA fails, re-review fails, blocked", {"MOCK_QA": "FAIL"}, None),
    scenario("5 malformed QA reply, blocked", {"MOCK_QA_RAW": "The plan seems fine to me."}, None),
    scenario("6 stage 2 provider failure, upstream gate blocks", {"MOCK_FAIL_STAGE": "stage_2_researcher"}, None),
    scenario("7 SaaS domain profile instead of healthcare", {}, {"domain_profile": "SaaS / Software", "domain_constraints": "Do not publish uptime, security, or customer logos until verified."}),
]


def main():
    workflow_path = Path("workflows/universal_ai_workforce_medical_clinic.yml")
    data = yaml.safe_load(workflow_path.read_text(encoding="utf-8"))
    out_root = Path("runs/demo")
    out_root.mkdir(parents=True, exist_ok=True)
    rows = []
    for index, (name, inputs, provider) in enumerate(SCENARIOS, start=1):
        result = runner.run_workflow(data, inputs, provider)
        outputs = result["outputs"] or {}
        receipt = json.loads(outputs.get("audit_receipt", "{}") or "{}")
        path = "blocked" if "blocked_qa_status" in outputs else "approved"
        folder = out_root / f"scenario_{index}"
        folder.mkdir(parents=True, exist_ok=True)
        record = {
            "scenario": name,
            "end_node": result["end_node"],
            "path": path,
            "publication_status": outputs.get("publication_status"),
            "blocked_by": receipt.get("blocked_by"),
            "domain_profile": receipt.get("domain_profile"),
            "visited": result["visited"],
            "trace": result["trace"],
            "outputs": outputs,
        }
        (folder / "outputs.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
        if "final_report" in outputs:
            (folder / "report.md").write_text(outputs["final_report"], encoding="utf-8")
        rows.append((name, result["end_node"], path, outputs.get("publication_status") or "-", receipt.get("blocked_by") or "-", receipt.get("domain_profile") or "-"))

    header = ("scenario", "end node", "path", "publication status", "blocked by", "domain")
    widths = [max(len(str(row[i])) for row in rows + [header]) for i in range(len(header))]
    line = " | ".join(str(header[i]).ljust(widths[i]) for i in range(len(header)))
    print(line)
    print("-" * len(line))
    for row in rows:
        print(" | ".join(str(row[i]).ljust(widths[i]) for i in range(len(row))))
    print(f"\nartifacts: {out_root}/scenario_1 .. scenario_{len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
