#!/usr/bin/env python3
"""Reproducible offline Judge Testing Kit for Universal AI Workforce v3.0."""

import json
import os
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_workflow as runner

WORKFLOW_PATH = Path("workflows/universal_ai_workforce_medical_clinic.yml")
DEMO_INPUT = Path("examples/judge_cybersecurity_morocco.json")

SCENARIOS = [
    ("A. Successful research + QA PASS (draft)", {}, "end_node_draft"),
    ("B. Partial research (continues with warning)", {"MOCK_RESEARCH_MODE": "partial"}, "end_node_draft"),
    ("C. Zero useful research results (blocked)", {"MOCK_RESEARCH_MODE": "failed"}, "end_node_blocked"),
    ("D. Tavily authentication failure (blocked)", {"MOCK_RESEARCH_MODE": "auth_error"}, "end_node_blocked"),
    ("E. Tavily timeout failure (blocked)", {"MOCK_RESEARCH_MODE": "timeout"}, "end_node_blocked"),
    ("F. Malformed Tavily JSON response (blocked)", {"MOCK_RESEARCH_MODE": "malformed"}, "end_node_blocked"),
    ("G. First QA FAIL -> Revision -> Second QA PASS", {"MOCK_QA": "FAIL", "MOCK_QA2": "PASS"}, "end_node_draft"),
    ("H. First QA FAIL -> Second QA FAIL (blocked)", {"MOCK_QA": "FAIL", "MOCK_QA2": "FAIL"}, "end_node_blocked"),
    ("I. Malformed QA verdict (blocked)", {"MOCK_QA_RAW": "looks fine"}, "end_node_blocked"),
    ("J. Upstream Stage 2 error (blocked)", {"MOCK_FAIL_STAGE": "stage_2_researcher"}, "end_node_blocked"),
    ("K. Human approval on blocked run (stays blocked)", {"MOCK_QA": "FAIL", "MOCK_QA2": "FAIL"}, "end_node_blocked"),
]


def main() -> int:
    data = yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8"))
    base_inputs = json.loads(DEMO_INPUT.read_text(encoding="utf-8"))

    passed = 0
    print(f"{'Scenario':<48} | {'Expected':<16} | {'Observed':<16} | {'Status'}")
    print("-" * 96)

    for name, env_overrides, expected_end in SCENARIOS:
        inputs = dict(base_inputs)
        if name.startswith("K."):
            inputs["human_approval"] = "APPROVE_FOR_PUBLICATION"

        old_env = {k: os.environ.get(k) for k in env_overrides}
        try:
            for k, v in env_overrides.items():
                os.environ[k] = v
            provider = runner.MockProvider(dict(os.environ))
            res = runner.run_workflow(data, inputs, provider, research_provider="mock")
            obs = res["end_node"]
            ok = obs == expected_end
            if ok:
                passed += 1
            print(f"{name:<48} | {expected_end:<16} | {obs:<16} | {'PASS' if ok else 'FAIL'}")
        finally:
            for k, old_v in old_env.items():
                if old_v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = old_v

    print(f"\nJudge Demo Summary: {passed}/{len(SCENARIOS)} scenarios passed (SIMULATED / MOCK).")
    return 0 if passed == len(SCENARIOS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
