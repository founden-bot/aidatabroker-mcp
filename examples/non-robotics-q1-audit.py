#!/usr/bin/env python3
"""
Q1 2027 Non-Robotics AI Dataset Audit & MCP Discovery Example
Zero dependencies (Python 3.9+ stdlib only).

Queries AIData.Broker's live Official MCP Registry server (broker.aidata/market,
https://aidata.broker/mcp) over Streamable HTTP for:
  1. Commercial-use licence check on a public Hugging Face dataset (check_dataset_licence)
  2. Commercially usable agent-trajectory & multilingual speech datasets (search_licensable_datasets)
  3. Live non-robotics market rates (get_market_rates)
  4. Anonymized Q1 commercial supply pipeline (browse_pipeline_supply)

Optional: set AIDATABROKER_API_KEY (from https://aidata.broker/datasets#licence)
for full row-level access across all 20 tables.
"""

import json
import os
import sys
import urllib.request

MCP_URL = "https://aidata.broker/mcp"


def mcp_call(tool: str, arguments: dict) -> dict:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": "aidatabroker-mcp-example/2026.12.21",
    }
    api_key = os.environ.get("AIDATABROKER_API_KEY", "").strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    payload = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": tool, "arguments": arguments},
        }
    ).encode("utf-8")
    req = urllib.request.Request(MCP_URL, data=payload, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw = resp.read().decode("utf-8")
    # Handle either plain JSON or SSE-wrapped JSON-RPC response
    for line in raw.splitlines():
        if line.startswith("data: "):
            raw = line[6:]
            break
    return json.loads(raw)


def show(label: str, res: dict) -> None:
    print(f"\n=== {label} ===")
    content = res.get("result", {}).get("content", [])
    if content and isinstance(content[0], dict) and "text" in content[0]:
        text = content[0]["text"]
        print(text[:900] + ("\n..." if len(text) > 900 else ""))
    else:
        print(json.dumps(res, indent=2)[:900])


def main() -> int:
    dataset = sys.argv[1] if len(sys.argv) > 1 else "openai/gsm8k"
    show(f"1. Live HF commercial licence check ({dataset})", mcp_call("check_dataset_licence", {"dataset": dataset}))
    show(
        "2. Commercially usable agent-trajectory datasets",
        mcp_call("search_licensable_datasets", {"area": "agents", "use": "yes", "limit": 5}),
    )
    show(
        "3. Multilingual speech market rates",
        mcp_call("get_market_rates", {"kind": "audio-speech"}),
    )
    show(
        "4. Anonymized Q1 commercial supply pipeline",
        mcp_call("browse_pipeline_supply", {"limit": 5}),
    )
    print("\nLocal zero-dependency checkers (run on your own machine, zero data uploaded):")
    print("  Agent sessions:  python3 tools/agent-sessions.py /path/to/traces")
    print("  Speech archives: python3 tools/speech-archive.py /path/to/audio")
    print("  Task sets:       python3 tools/task-set.py /path/to/tasks")
    print("  Web tools:       https://aidata.broker/tools/agent-session-check")
    print("  Full MCP key:    https://aidata.broker/datasets#licence")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
