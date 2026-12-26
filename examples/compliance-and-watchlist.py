#!/usr/bin/env python3
"""
AIData.Broker AB 2013 / EU AI Act Compliance Check & Dataset Watchlist example.

1. Keyless mode (zero credentials): queries the public MCP tool check_training_datasets
   and returns the readiness_scorecard + public selection rows.
2. Licensed mode (export AIDATA_BROKER_API_KEY=adb_...): calls POST /api/datasets/compliance-check
   across all 785 vetted datasets and polls GET /api/datasets/watchlist for upstream licence drift
   and newly published commercial fees.

Get an instant Market Data Licence key ($490/mo or $4,900/yr, 1-click Stripe Checkout):
https://aidata.broker/licensable-datasets/documentation#licence
"""

import json
import os
import sys
import urllib.error
import urllib.request

BASE = "https://aidata.broker"
API_KEY = os.environ.get("AIDATA_BROKER_API_KEY", "").strip()

SAMPLE_DATASETS = [
    "open-r1/OpenR1-Math-220k",
    "princeton-nlp/SWE-bench_Verified",
    "HuggingFaceTB/smoltalk",
    "berkeley-nest/Nectar",
]


def post_json(url: str, payload: dict, headers: dict | None = None) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json", **(headers or {})},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_json(url: str, headers: dict | None = None) -> dict:
    req = urllib.request.Request(url, headers={"Accept": "application/json", **(headers or {})}, method="GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    if API_KEY:
        auth = {"Authorization": f"Bearer {API_KEY}"}
        report = post_json(f"{BASE}/api/datasets/compliance-check", {"datasets": SAMPLE_DATASETS}, auth)
        print("Compliance Scorecard (full 785-dataset catalog):")
        print(json.dumps(report.get("scorecard", {}), indent=2))

        watchlist = get_json(f"{BASE}/api/datasets/watchlist?category=model-policy&area=agents", auth)
        print("\nAgent datasets with upstream model-output restrictions:")
        print(json.dumps(watchlist.get("summary", {}), indent=2))
        return 0

    # Keyless MCP check (public selection + counts of matched gated datasets)
    mcp_res = post_json(
        f"{BASE}/mcp",
        {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "check_training_datasets",
                "arguments": {"datasets": SAMPLE_DATASETS},
            },
        },
        {"Accept": "application/json, text/event-stream"},
    )
    text = mcp_res.get("result", {}).get("content", [{}])[0].get("text", "{}")
    parsed = json.loads(text)
    print("Public MCP check_training_datasets scorecard:")
    print(json.dumps(parsed.get("readiness_scorecard", {}), indent=2))
    print(f"Filled: {parsed.get("filled_in")}, Gated on record: {parsed.get("on_record_not_shown")}")
    print("Set AIDATA_BROKER_API_KEY (https://aidata.broker/licensable-datasets/documentation#licence) for full 785-dataset CI/CD checks.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.read().decode("utf-8", errors="replace")}", file=sys.stderr)
        sys.exit(1)
