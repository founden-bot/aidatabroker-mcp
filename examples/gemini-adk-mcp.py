"""Google Gemini / ADK MCP + A2A example for AIData.Broker (pip install aidata-broker==2027.1.2).

Connects Google Gemini CLI or Google ADK agents to:
- Remote MCP Server: https://aidata.broker/mcp (23 tools; Gemini extension manifest in gemini-extension.json)
- Stateless A2A Agent Card: https://aidata.broker/.well-known/agent-card.json -> https://aidata.broker/api/a2a
- Keyless pre-licensing verifier: https://aidata.broker/api/datasets/verify
"""

from __future__ import annotations

import json
import urllib.request

from aidata_broker import MarketClient

AGENT_CARD_URL = "https://aidata.broker/.well-known/agent-card.json"
MCP_URL = "https://aidata.broker/mcp"


def inspect_agent_card() -> dict:
    req = urllib.request.Request(AGENT_CARD_URL, headers={"User-Agent": "aidata-broker-gemini-example/2027.1.2"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    card = inspect_agent_card()
    print(f"A2A Agent: {card.get('name')} | Endpoint: {card.get('url')}")
    client = MarketClient()
    fit = client.verify_dataset_fit(table_id="vendors", use_case="ml-dataset-sourcing")
    print(
        "Vendors table fit:",
        json.dumps(
            {
                "verdict": fit.get("verdict"),
                "verdictLabel": fit.get("verdictLabel"),
                "verdictHeadline": fit.get("verdictHeadline"),
                "slice": fit.get("slice"),
            },
            indent=2,
        ),
    )
    a2a = client.a2a_send("How many RL environment builders are tracked and how do we license the full table?")
    print("A2A response state:", a2a.get("result", {}).get("status", {}).get("state"))


if __name__ == "__main__":
    main()
