#!/usr/bin/env python3
"""Bulk-update the LLM provider and model across all LLM nodes in a Dify workflow YAML."""

import argparse
import sys
from pathlib import Path
import yaml

DEFAULT_WORKFLOW = Path("workflows/universal_ai_workforce_medical_clinic.yml")


def switch_model(workflow_path: Path, provider: str, model: str) -> int:
    """Update provider and model name on every LLM node in the workflow YAML."""
    if not workflow_path.exists():
        print(f"Error: Workflow file not found: {workflow_path}", file=sys.stderr)
        return 1

    with workflow_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    nodes = data.get("workflow", {}).get("graph", {}).get("nodes", [])
    updated_count = 0

    for node in nodes:
        node_data = node.get("data", {})
        if node_data.get("type") == "llm":
            model_cfg = node_data.setdefault("model", {})
            model_cfg["provider"] = provider
            model_cfg["name"] = model
            updated_count += 1

    with workflow_path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)

    print(f"Updated {updated_count} LLM nodes in {workflow_path} -> provider='{provider}', model='{model}'")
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
    args = parser.parse_args()
    return switch_model(args.file, args.provider, args.model)


if __name__ == "__main__":
    raise SystemExit(main())
