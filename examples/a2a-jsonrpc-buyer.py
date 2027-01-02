"""Stateless A2A JSON-RPC 2.0 buyer workflow against https://aidata.broker/api/a2a.

Works with zero API key for discovery, coverage verification, and self-serve Market Data Licence links
($490/month or $4,900/year at https://aidata.broker/datasets) or free Q1 sourcing (/acquire).
"""

from __future__ import annotations

from aidata_broker import MarketClient


def main() -> None:
    client = MarketClient()
    prompts = [
        "What is the commercial licensing breakdown across the 785 audited licensable datasets?",
        "Which RL environment builders have the largest disclosed revenue?",
        "How can an enterprise AI team license all 20 market tables via Stripe or AWS Marketplace?",
    ]
    for prompt in prompts:
        res = client.a2a_send(prompt)
        status = res.get("result", {}).get("status", {})
        print("Q:", prompt)
        print("State:", status.get("state"))
        parts = status.get("message", {}).get("parts", [])
        if parts:
            text = parts[0].get("text", "")
            print(text[:500])
            print("-" * 60)


if __name__ == "__main__":
    main()
