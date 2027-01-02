"""LangChain tool wrapper for AIData.Broker (pip install aidata-broker==2027.1.2 langchain-core).

Gives any LangChain or LangGraph agent keyless access to:
1. Pre-licensing dataset fit & schema verification across all 20 market tables (/api/datasets/verify)
2. Stateless A2A JSON-RPC 2.0 market-rate, buyer-term, and RL-environment queries (/api/a2a)
3. Full commercial table licensing ($490/month or $4,900/year at https://aidata.broker/datasets)
"""

from __future__ import annotations

import json
from typing import Optional

from aidata_broker import MarketClient

try:
    from langchain_core.tools import tool
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Install langchain-core: pip install langchain-core aidata-broker==2027.1.2") from exc

_client = MarketClient()


@tool("aidata_verify_dataset_fit")
def aidata_verify_dataset_fit(
    table: str = "licensable-datasets",
    use_case: str = "ml-dataset-sourcing",
    topic: Optional[str] = None,
) -> str:
    """Check live schema, column fill rates, licence rules, and sample counts before licensing a table."""
    res = _client.verify_dataset_fit(table_id=table, use_case=use_case, topic_filter=topic)
    return json.dumps(res, indent=2)


@tool("aidata_market_a2a_query")
def aidata_market_a2a_query(question: str) -> str:
    """Ask AIData.Broker's A2A JSON-RPC 2.0 agent about AI training data prices, RL builders, or commercial datasets."""
    res = _client.a2a_send(question)
    return json.dumps(res, indent=2)


if __name__ == "__main__":
    print(aidata_verify_dataset_fit.invoke({"table": "licensable-datasets", "use_case": "ml-dataset-sourcing"}))
