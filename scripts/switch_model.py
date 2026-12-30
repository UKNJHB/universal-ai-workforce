"""Bulk-update the LLM provider and model across all LLM nodes in a Dify workflow YAML."""

import argparse
import shutil
import sys
from pathlib import Path

import yaml

DEFAULT_WORKFLOW = Path("workflows/universal_ai_workforce_medical_clinic.yml")

DEFAULT_MESSAGE = "[ERROR - {stage} FAILED] Unable to generate output. Check the model provider connection and the selected model, then rerun the workflow."

STAGE_LABELS = {
    "stage_1_ops_planner": "STAGE 1 OPS PLANNER",
    "stage_2_researcher": "STAGE 2 RESEARCHER",
    "stage_3_strategy": "STAGE 3 STRATEGY PLANNER",
    "stage_4_execution": "STAGE 4 EXECUTION BUILDER",
    "stage_5_qa": "STAGE 5 QA & REVIEWER",
    "stage_6_marketing": "STAGE 6 MARKETING SPECIALIST",
    "stage_7_reporter": "STAGE 7 EXECUTIVE SYNTHESIZER",
}


def switch_model(workflow_path: Path, provider: str, model: str, backup: bool, dry_run: bool, sanitize_defaults: bool) -> int:
    """Update provider and model name on every LLM node in the workflow YAML."""
    if not workflow_path.exists():
        print(f"Error: Workflow file not found: {workflow_path}", file=sys.stderr)
        return 1

    with workflow_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    nodes = data.get("workflow", {}).get("graph", {}).get("nodes", [])
    updated_count = 0
    sanitized_count = 0

    for node in nodes:
        node_data = node.get("data", {})
        if node_data.get("type") != "llm":
            continue
        model_cfg = node_data.setdefault("model", {})
        model_cfg["provider"] = provider
        model_cfg["name"] = model
        updated_count += 1
        if sanitize_defaults:
            stage_id = node.get("id", "")
            label = STAGE_LABELS.get(stage_id)
            if label is None:
                label = stage_id.upper() if stage_id else "UNKNOWN STAGE"
            defaults = node_data.get("default_value") or []
            if defaults and isinstance(defaults, list) and isinstance(defaults[0], dict) and "value" in defaults[0]:
                current = str(defaults[0]["value"])
                if stage_id == "stage_5_qa":
                    defaults[0]["value"] = (
                        "QA_STATUS: FAIL\n"
                        "REASON: " + DEFAULT_MESSAGE.format(stage=label) + "\n"
                        "All marketing content must be marked NOT APPROVED."
                    )
                elif stage_id == "stage_6_marketing":
                    defaults[0]["value"] = (
                        "MARKETING_STATUS: NOT APPROVED - DRAFT ONLY\n"
                        + DEFAULT_MESSAGE.format(stage=label)
                    )
                else:
                    defaults[0]["value"] = DEFAULT_MESSAGE.format(stage=label)
                sanitized_count += 1

    if dry_run:
        print(f"Dry run: would update {updated_count} LLM nodes in {workflow_path} -> provider='{provider}', model='{model}'")
        if sanitize_defaults:
            print(f"Dry run: would rewrite {sanitized_count} default error messages")
        return 0

    if backup:
        backup_path = workflow_path.with_name(workflow_path.name + ".bak")
        shutil.copy2(workflow_path, backup_path)
        print(f"Backup written to {backup_path}")

    with workflow_path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)

    print(f"Updated {updated_count} LLM nodes in {workflow_path} -> provider='{provider}', model='{model}'")
    if sanitize_defaults:
        print(f"Rewrote {sanitized_count} default error messages to provider neutral text")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bulk-switch LLM provider and model across all 7 AI Employee nodes in a Dify workflow YAML."
    )
    parser.add_argument(
        "--provider",
        required=True,
        help="Dify model provider ID (e.g., ollama, langgenius/ollama/ollama, openrouter, openai)",
    )
    parser.add_argument(
        "--model",
        required=True,
        help="Model name/ID (e.g., llama3.2:3b, meta-llama/llama-3.3-70b-instruct:free)",
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_WORKFLOW,
        help=f"Path to Dify workflow YAML (default: {DEFAULT_WORKFLOW})",
    )
    parser.add_argument(
        "--backup",
        action="store_true",
        help="Write a .bak copy of the workflow next to the original before modifying it",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report what would change without writing the file",
    )
    parser.add_argument(
        "--sanitize-defaults",
        action="store_true",
        help="Rewrite stale provider references inside default error messages",
    )
    args = parser.parse_args()
    return switch_model(args.file, args.provider, args.model, args.backup, args.dry_run, args.sanitize_defaults)


if __name__ == "__main__":
    raise SystemExit(main())
