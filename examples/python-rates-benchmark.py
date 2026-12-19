"""Zero-dependency Python client for AIData.Broker's remote MCP server & public aggregate rates.

Usage:
  python3 examples/python-rates-benchmark.py
  AIDATABROKER_API_KEY="adb_..." python3 examples/python-rates-benchmark.py
"""
import json
import os
import urllib.request

MCP_URL = "https://aidata.broker/mcp"
API_KEY = os.environ.get("AIDATABROKER_API_KEY")


def mcp_call(tool_name: str, arguments: dict) -> dict:
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    body = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }).encode("utf-8")
    req = urllib.request.Request(MCP_URL, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw)


if __name__ == "__main__":
    print("=== 1. Market Rates for Video Training Data ===")
    rates = mcp_call("get_market_rates", {"kind": "video"})
    print(json.dumps(rates.get("result", {}), indent=2)[:1200])

    print("\n=== 2. Buyers of Private Source Code ===")
    buyers = mcp_call("find_buyers", {"kind": "source-code"})
    print(json.dumps(buyers.get("result", {}), indent=2)[:1200])
