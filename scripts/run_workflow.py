"""Local runner for the Universal AI Workforce Dify workflow YAML.

Executes the real graph from the YAML file: deterministic code nodes, if-else gates,
variable aggregators, end nodes, and a pluggable LLM provider layer
(mock offline provider, Ollama, or any OpenAI compatible endpoint).
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml

DEFAULT_WORKFLOW = Path("workflows/universal_ai_workforce_medical_clinic.yml")

PASS_LINE = 'QA_VERDICT_JSON: {"qa_pass": true}'


class ProviderError(RuntimeError):
    pass


def resolve(selector, state):
    node_id, key = selector[0], selector[1] if len(selector) > 1 else "text"
    return state.get(node_id, {}).get(key, "")


class MockProvider:
    name = "mock"

    def __init__(self, env):
        self.env = env

    def generate(self, node, system_prompt, user_prompt):
        nid = node["id"]
        if self.env.get("MOCK_FAIL_STAGE", "") == nid:
            raise ProviderError(f"simulated provider failure for {nid}")
        raw = self.env.get("MOCK_QA_RAW", "") if nid in ("stage_5_qa", "stage_5b_qa") else ""
        if raw:
            return raw
        if nid == "stage_1_ops_planner":
            return (
                "1. Project Scope: low-cost digital communication plan for the supplied goal.\n"
                "2. Core Requirements: verified contact details, bilingual content, human sign-off.\n"
                "3. Constraints: minimal budget; sector guardrails applied; no fabricated facts.\n"
                "4. Deliverables: strategy brief, roadmap, 30-day calendar, KPIs, draft posts.\n"
                "5. Supplied Public URLs / Verified Facts: NONE_SUPPLIED.\n"
                "6. Domain Profile: active profile guardrails recorded."
            )
        if nid == "stage_2_researcher":
            return (
                "1. Public Online Presence: [REQUIRES MANUALLY SUPPLIED PUBLIC URLs - Web search unavailable]\n"
                "2. Low-Cost Tools: Google Business Profile, WhatsApp Business, simple static site.\n"
                "3. Comparable Projects: [NEEDS VERIFICATION]\n"
                "4. Communication Best Practices: local language accessibility, clear contact info, ethical disclaimers.\n"
                "EVIDENCE LEDGER:\n"
                "| Claim | Source | Status |\n"
                "| Local search listing exists | none supplied | REQUIRES MANUAL URL |\n"
                "| Messaging channel is preferred | assumption | NEEDS VERIFICATION |"
            )
        if nid == "stage_3_strategy":
            return (
                "1. Positioning & Tone: trustworthy, accessible, audience-first.\n"
                "2. Priority Channels: Google Business Profile, WhatsApp Business, social page [NEEDS VERIFICATION].\n"
                "3. Verification Gaps: hours, services, contact details [NEEDS VERIFICATION].\n"
                "4. Strategic Guardrails: no paid ads dependency, human approval required."
            )
        if nid == "stage_4_execution":
            return (
                "1. 4-Week Roadmap: W1 verify facts, W2 set up channels, W3 publish approved posts, W4 review.\n"
                "2. 30-Day Calendar: weekly themes using [NEEDS VERIFICATION] placeholders.\n"
                "3. Communication Improvements: FAQ template, bilingual signs.\n"
                "4. KPIs: aggregate views and response time, no individual tracking."
            )
        if nid == "stage_5_qa":
            verdict = self.env.get("MOCK_QA", "PASS").upper()
            if verdict == "FAIL":
                return (
                    'QA_VERDICT_JSON: {"qa_pass": false}\n'
                    "FINDINGS: pricing mentioned without a verified source; one unverified benchmark.\n"
                    "APPROVED_PLAN_SUMMARY: none, all sections require correction."
                )
            return (
                PASS_LINE + "\n"
                "FINDINGS: no fabricated facts; unverified items flagged; privacy safe.\n"
                "APPROVED_PLAN_SUMMARY: four week roadmap with placeholders, aggregate KPIs only."
            )
        if nid == "revision_agent":
            return (
                "1. 4-Week Roadmap: W1 verify facts, W2 set up channels, W3 publish approved posts, W4 review.\n"
                "2. 30-Day Calendar: weekly themes using [NEEDS VERIFICATION] placeholders only.\n"
                "3. Communication Improvements: FAQ template, bilingual signs.\n"
                "4. KPIs: aggregate views and response time, no individual tracking. Revised to remove fabricated pricing."
            )
        if nid == "stage_5b_qa":
            verdict = self.env.get("MOCK_QA2", self.env.get("MOCK_QA", "PASS")).upper()
            if verdict == "FAIL":
                return (
                    'QA_VERDICT_JSON: {"qa_pass": false}\n'
                    "FINDINGS: revised plan still missing verified support for one claim.\n"
                    "APPROVED_PLAN_SUMMARY: none."
                )
            return (
                PASS_LINE + "\n"
                "FINDINGS: revision resolved all previous findings; markers preserved.\n"
                "APPROVED_PLAN_SUMMARY: safe execution elements confirmed in the revised plan."
            )
        if nid == "stage_6_marketing":
            return (
                "MARKETING_STATUS: DRAFT - AWAITING HUMAN APPROVAL\n"
                "Post 1: How to reach us, hours [NEEDS VERIFICATION].\n"
                "Post 2: Appointment etiquette, contact info [NEEDS VERIFICATION].\n"
                "Post 3: Seasonal awareness with a general disclaimer.\n"
                "Distribution: two to three posts per week on the primary local channel.\n"
                "HANDOFF: QA_VERDICT_JSON: {\"qa_pass\": true}; APPROVED_PLAN_SUMMARY preserved."
            )
        if nid == "stage_7_reporter":
            return (
                "## QA Verdict (PASS/FAIL)\nQA_VERDICT_JSON: {\"qa_pass\": true}. QA audit passed with unverified items flagged.\n\n"
                "## Audit Findings & Unverified Claims\nEvidence Ledger statuses preserved; open items: hours, services, contact details [NEEDS VERIFICATION].\n\n"
                "## Execution Plan\nFour week roadmap with 30-day calendar of draft themes and aggregate KPIs.\n\n"
                "## Human-in-the-Loop Approval Checklist\n- [ ] Confirm hours, services, contact details [NEEDS VERIFICATION].\n- [ ] Review all draft posts before publication."
            )
        return f"mock output for {nid}"


class OllamaProvider:
    name = "ollama"

    def __init__(self, base_url, model_override, num_ctx=0, timeout=600):
        self.base_url = base_url.rstrip("/")
        self.model_override = model_override
        self.num_ctx = num_ctx
        self.timeout = timeout

    def generate(self, node, system_prompt, user_prompt):
        model = self.model_override or node["data"].get("model", {}).get("name", "llama3.2:3b")
        payload = {
            "model": model,
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        options = {}
        temperature = node["data"].get("model", {}).get("completion_params", {}).get("temperature")
        if temperature is not None:
            options["temperature"] = temperature
        if self.num_ctx:
            options["num_ctx"] = self.num_ctx
        if options:
            payload["options"] = options
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(self.base_url + "/api/chat", data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ProviderError(f"ollama request failed: {exc}") from exc
        if "error" in body:
            raise ProviderError(f"ollama error: {body['error']}")
        return body.get("message", {}).get("content", "")


class OpenAICompatibleProvider:
    name = "openai"

    def __init__(self, base_url, api_key, model_override):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model_override = model_override

    def generate(self, node, system_prompt, user_prompt):
        model = self.model_override or node["data"].get("model", {}).get("name", "llama3.2:3b")
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=data,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.api_key}"},
        )
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ProviderError(f"openai compatible request failed: {exc}") from exc
        choices = body.get("choices", [])
        if not choices:
            raise ProviderError("provider returned no choices")
        return choices[0].get("message", {}).get("content", "")


def evaluate_condition(condition, state):
    text = resolve(condition["variable_selector"], state)
    operator = condition["comparison_operator"]
    value = condition.get("value", "")
    if operator == "contains":
        return value in text
    if operator == "not contains":
        return value not in text
    if operator == "start with":
        return text.startswith(value)
    if operator == "end with":
        return text.endswith(value)
    if operator == "is":
        return text == value
    if operator == "is not":
        return text != value
    if operator == "empty":
        return len(text.strip()) == 0
    if operator == "not empty":
        return len(text.strip()) != 0
    raise ValueError(f"unsupported comparison operator: {operator}")


def evaluate_gate(node, state):
    for case in node["data"].get("cases", []):
        outcomes = [evaluate_condition(condition, state) for condition in case.get("conditions", [])]
        if not outcomes:
            continue
        if case.get("logical_operator") == "or":
            matched = any(outcomes)
        else:
            matched = all(outcomes)
        if matched:
            return case.get("case_id", "true")
    return "false"


def run_code_node(node, state):
    code = node["data"].get("code", "")
    namespace = {}
    exec(code, namespace)
    main_fn = namespace.get("main")
    if main_fn is None:
        raise RuntimeError(f"code node {node['id']} has no main function")
    kwargs = {}
    for variable in node["data"].get("variables", []):
        kwargs[variable["variable"]] = resolve(variable["value_selector"], state)
    return main_fn(**kwargs) or {}


def llm_call_with_retry(provider, node, system_prompt, user_prompt, log):
    retry = node["data"].get("retry_config") or {}
    attempts = 1 + (retry.get("max_retries", 0) if retry.get("retry_enabled") else 0)
    interval = retry.get("retry_interval", 0) / 1000.0
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            return provider.generate(node, system_prompt, user_prompt)
        except ProviderError as exc:
            last_error = exc
            log(f"  attempt {attempt}/{attempts} failed: {exc}")
            if attempt < attempts:
                time.sleep(interval)
    defaults = node["data"].get("default_value") or []
    default_text = defaults[0].get("value", "") if defaults else ""
    if node["data"].get("error_strategy") == "default-value" and default_text:
        log(f"  falling back to the node default text after {attempts} attempts: {last_error}")
        return default_text
    raise ProviderError(str(last_error))




def _redact_secrets(text: str) -> str:
    if not text:
        return text
    key = os.environ.get("TAVILY_API_KEY", "")
    if key:
        text = text.replace(key, "[REDACTED_TAVILY_KEY]")
    text = re.sub(r"tvly-[A-Za-z0-9_-]+", "[REDACTED_TAVILY_KEY]", text)
    return text


def _mock_tavily_response(nid: str, query: str) -> tuple[str, int]:
    mode = os.environ.get("MOCK_RESEARCH_MODE", "complete").lower()
    if mode == "auth_error":
        return json.dumps({"error": "Invalid API key (401 Unauthorized)"}), 401
    if mode == "timeout":
        return json.dumps({"error": "Request timed out"}), 0
    if mode == "malformed":
        return "{not-valid-json", 200
    if mode == "failed":
        return json.dumps({"results": []}), 200
    if mode == "partial" and nid != "tavily_market_search":
        return json.dumps({"results": []}), 200

    fixtures = {
        "tavily_market_search": [
            {
                "title": "[SIMULATED / MOCK] Morocco SME Digital & Cyber Readiness Brief",
                "url": "https://example.org/morocco-sme-cyber-readiness",
                "content": "SIMULATED / MOCK DATA: Small businesses in Morocco increasingly adopt cloud tools and need basic employee security awareness.",
                "published_date": "2025-11-01",
                "score": 0.91,
            },
            {
                "title": "[SIMULATED / MOCK] Regional Cybersecurity Awareness Trends",
                "url": "https://example.com/regional-cyber-trends",
                "content": "SIMULATED / MOCK DATA: Phishing and weak passwords remain top risks for resource-constrained SMEs.",
                "published_date": "2025-10-15",
                "score": 0.87,
            },
        ],
        "tavily_competitor_search": [
            {
                "title": "[SIMULATED / MOCK] Local IT & Security Providers Directory",
                "url": "https://example.net/morocco-it-security-providers",
                "content": "SIMULATED / MOCK DATA: Existing providers focus on enterprise compliance rather than 4-week SME sprints.",
                "published_date": "2025-09-20",
                "score": 0.84,
            }
        ],
        "tavily_pricing_search": [
            {
                "title": "[SIMULATED / MOCK] SME Security Training Pricing Benchmarks",
                "url": "https://example.org/sme-security-pricing",
                "content": "SIMULATED / MOCK DATA: Publicly listed entry packages are scarce; custom quotes dominate.",
                "published_date": "2025-08-10",
                "score": 0.79,
            }
        ],
    }
    return json.dumps({"results": fixtures.get(nid, []), "usage": {"credits": 1}}), 200


def execute_http_request(node, state, research_provider: str, log):
    nid = node["id"]
    url = substitute(node["data"].get("url", ""), state)
    body_items = (node["data"].get("body") or {}).get("data") or []
    raw_body = substitute(body_items[0].get("value", "{}"), state) if body_items else "{}"

    if research_provider == "mock":
        try:
            q = json.loads(raw_body).get("query", "")
        except Exception:
            q = ""
        log(f"  [SIMULATED / MOCK] {nid} query={q[:60]}")
        body, status = _mock_tavily_response(nid, q)
        return {"body": body, "status_code": str(status), "headers": "{}"}

    api_key = os.environ.get("TAVILY_API_KEY", "").strip()
    if not api_key:
        raise ProviderError("TAVILY_API_KEY environment variable is required for --research-provider tavily")

    timeout_cfg = node["data"].get("timeout") or {}
    timeout_sec = int(timeout_cfg.get("read", 20))
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
    req = urllib.request.Request(url, data=raw_body.encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            resp_body = resp.read().decode("utf-8", errors="replace")
            return {"body": _redact_secrets(resp_body), "status_code": str(resp.status), "headers": "{}"}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace") if exc.fp else str(exc)
        return {"body": _redact_secrets(err_body), "status_code": str(exc.code), "headers": "{}"}
    except Exception as exc:
        return {"body": json.dumps({"error": _redact_secrets(str(exc)), "results": []}), "status_code": "0", "headers": "{}"}


def run_workflow(data, inputs, provider, log=None, research_provider='mock'):
    log = log or (lambda message: None)
    graph = data["workflow"]["graph"]
    nodes = {node["id"]: node for node in graph["nodes"]}
    edges = graph["edges"]
    state = {}
    trace = []

    start = nodes["start_node"]
    start_outputs = {}
    for variable in start["data"].get("variables", []):
        name = variable["variable"]
        if name in inputs and inputs[name] not in (None, ""):
            start_outputs[name] = str(inputs[name])
        else:
            start_outputs[name] = str(variable.get("default", "") or "")
    state["start_node"] = start_outputs
    trace.append({"node": "start_node", "type": "start"})

    current = None
    outgoing = [edge for edge in edges if edge["source"] == "start_node"]
    if not outgoing:
        raise RuntimeError("start node has no outgoing edge")
    current = outgoing[0]["target"]

    visited = []
    end_payload = None
    end_node_id = None
    while True:
        node = nodes[current]
        node_type = node["data"].get("type")
        visited.append(current)
        if node_type == "llm":
            log(f"[llm] {node['data'].get('title', current)}")
            parts = node["data"].get("prompt_template", [])
            system_prompt = ""
            user_prompt = ""
            for part in parts:
                text = part.get("text", "")
                if part.get("role") == "system":
                    system_prompt = substitute(text, state)
                else:
                    user_prompt = substitute(text, state)
            output = llm_call_with_retry(provider, node, system_prompt, user_prompt, log)
            state[current] = {"text": output}
            trace.append({"node": current, "type": "llm", "chars": len(output)})
        elif node_type == "code":
            log(f"[code] {node['data'].get('title', current)}")
            result = run_code_node(node, state)
            state[current] = {key: str(value) for key, value in result.items()}
            trace.append({"node": current, "type": "code", "outputs": sorted(result.keys())})
        elif node_type == "if-else":
            handle = evaluate_gate(node, state)
            log(f"[gate] {node['data'].get('title', current)} -> {handle}")
            state[current] = {"branch": handle}
            trace.append({"node": current, "type": "if-else", "branch": handle})
            next_edges = [edge for edge in edges if edge["source"] == current and edge["sourceHandle"] == handle]
            if not next_edges:
                raise RuntimeError(f"gate {current} has no edge for branch {handle}")
            current = next_edges[0]["target"]
            continue
        elif node_type == "variable-aggregator":
            log(f"[aggregator] {node['data'].get('title', current)}")
            chosen = ""
            for selector in node["data"].get("variables", []):
                value = resolve(selector, state)
                if value and value.strip():
                    chosen = value
                    break
            state[current] = {"output": chosen}
            trace.append({"node": current, "type": "variable-aggregator", "chars": len(chosen)})
        elif node_type == "end":
            log(f"[end] {node['data'].get('title', current)}")
            end_payload = {}
            for output in node["data"].get("outputs", []):
                end_payload[output["variable"]] = resolve(output["value_selector"], state)
            end_node_id = current
            trace.append({"node": current, "type": "end", "variables": sorted(end_payload.keys())})
            break
        elif node_type == "http-request":
            log(f"[http-request] {node['data'].get('title', current)} ({research_provider})")
            res = execute_http_request(node, state, research_provider, log)
            state[current] = res
            trace.append({"node": current, "type": "http-request", "status_code": res.get("status_code"), "mode": research_provider})
        else:
            raise RuntimeError(f"unsupported node type: {node_type}")

        outgoing = [edge for edge in edges if edge["source"] == current]
        if not outgoing:
            raise RuntimeError(f"node {current} has no outgoing edge and is not an end node")
        current = outgoing[0]["target"]

    return {"state": state, "trace": trace, "visited": visited, "end_node": end_node_id, "outputs": end_payload}


def substitute(template, state):
    pattern = re.compile(r"\{\{#([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)#\}\}")

    def replace(match):
        return resolve([match.group(1), match.group(2)], state)

    return pattern.sub(replace, template)


def build_provider(args):
    if args.provider == "mock":
        return MockProvider(dict(os.environ))
    if args.provider == "ollama":
        return OllamaProvider(args.ollama_base_url, args.model, args.num_ctx, args.timeout)
    if args.provider == "openai":
        api_key = args.api_key or os.environ.get("OPENAI_API_KEY", "")
        if not api_key:
            raise SystemExit("Error: --api-key or OPENAI_API_KEY is required for the openai provider")
        return OpenAICompatibleProvider(args.openai_base_url, api_key, args.model)
    raise SystemExit(f"Error: unknown provider {args.provider}")


def main():
    parser = argparse.ArgumentParser(description="Run the Universal AI Workforce workflow YAML locally.")
    parser.add_argument("--file", type=Path, default=DEFAULT_WORKFLOW, help=f"Path to the workflow YAML (default: {DEFAULT_WORKFLOW})")
    parser.add_argument("--provider", choices=["mock", "ollama", "openai"], default="mock", help="LLM provider layer (default: mock)")
    parser.add_argument("--model", default="", help="Override the model name for every LLM call")
    parser.add_argument("--ollama-base-url", default="http://localhost:11434", help="Ollama base URL")
    parser.add_argument("--num-ctx", type=int, default=0, help="Ollama context size override, 0 keeps the model default")
    parser.add_argument("--timeout", type=int, default=600, help="Per request timeout in seconds for the ollama provider")
    parser.add_argument("--openai-base-url", default="https://api.openai.com/v1", help="OpenAI compatible base URL")
    parser.add_argument("--api-key", default="", help="API key for the openai provider")
    parser.add_argument("--inputs", type=Path, default=None, help="JSON file with the Start node inputs")
    parser.add_argument("--out", type=Path, default=Path("runs/last"), help="Directory for outputs (default: runs/last)")
    parser.add_argument("--quiet", action="store_true", help="Suppress the step log")
    args = parser.parse_args()

    if not args.file.exists():
        print(f"Error: workflow file not found: {args.file}", file=sys.stderr)
        return 1
    data = yaml.safe_load(args.file.read_text(encoding="utf-8"))
    inputs = {}
    if args.inputs is not None:
        if not args.inputs.exists():
            print(f"Error: inputs file not found: {args.inputs}", file=sys.stderr)
            return 1
        inputs = json.loads(args.inputs.read_text(encoding="utf-8"))

    log = (lambda message: None) if args.quiet else (lambda message: (print(message, flush=True)))

    provider = build_provider(args)
    started = time.time()
    result = run_workflow(data, inputs, provider, log)
    elapsed = round(time.time() - started, 2)

    args.out.mkdir(parents=True, exist_ok=True)
    outputs = result["outputs"] or {}
    record = {
        "provider": provider.name,
        "model_override": args.model,
        "inputs": inputs,
        "end_node": result["end_node"],
        "outputs": outputs,
        "trace": result["trace"],
        "visited": result["visited"],
        "elapsed_seconds": elapsed,
    }
    (args.out / "outputs.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    (args.out / "node_outputs.json").write_text(json.dumps(result["state"], indent=2, ensure_ascii=False), encoding="utf-8")

    if "final_report" in outputs:
        (args.out / "report.md").write_text(outputs["final_report"], encoding="utf-8")
    if "execution_plan" in outputs and "blocked_qa_status" in outputs:
        (args.out / "blocked_summary.md").write_text(
            "# Blocked run\n\n## QA verdict\n\n" + outputs["blocked_qa_status"] + "\n\n## Execution plan\n\n" + outputs["execution_plan"],
            encoding="utf-8",
        )

    print(f"\nend node: {result['end_node']}")
    print(f"path: {'blocked' if 'blocked_qa_status' in outputs else 'approved'}")
    print(f"outputs: {sorted(outputs.keys())}")
    if "publication_status" in outputs:
        print(f"publication_status: {outputs['publication_status']}")
    print(f"elapsed: {elapsed}s")
    print(f"artifacts: {args.out}/outputs.json, {args.out}/node_outputs.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
